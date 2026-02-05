from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.fee import FeePayment, FeeStructure, LedgerEntry, LedgerEntryType, Scholarship
from app.models.student import Student
from app.models.user import RoleEnum, User
from app.schemas.fee import (
    FeeChargeCreate,
    FeePaymentCreate,
    FeePaymentOut,
    FeePaymentUpdate,
    FeeStructureCreate,
    FeeStructureOut,
    LedgerEntryOut,
    FeeSummaryOut,
    ScholarshipCreate,
    ScholarshipOut,
)
from app.services.fees import fee_summary
from app.services.audit import log_event

router = APIRouter()


def _receipt_no(student_id: int) -> str:
    return f"RCPT-{student_id}-{int(datetime.now(timezone.utc).timestamp())}"


@router.get("/structures", response_model=list[FeeStructureOut])
async def list_structures(session: AsyncSession = Depends(get_session)) -> list[FeeStructureOut]:
    result = await session.execute(select(FeeStructure))
    return list(result.scalars().all())


@router.post("/structures", response_model=FeeStructureOut, status_code=status.HTTP_201_CREATED)
async def create_structure(
    payload: FeeStructureCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.finance)),
) -> FeeStructureOut:
    structure = FeeStructure(
        department_id=payload.department_id,
        program=payload.program,
        semester=payload.semester,
        amount_total=payload.amount_total,
        currency=payload.currency,
    )
    session.add(structure)
    await session.commit()
    await session.refresh(structure)
    await log_event(
        session=session,
        action="create",
        entity_type="fee_structure",
        entity_id=structure.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return structure


@router.post("/charge", status_code=status.HTTP_201_CREATED)
async def charge_fee(
    payload: FeeChargeCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.finance)),
) -> dict:
    student = await session.execute(select(Student).where(Student.id == payload.student_id))
    if not student.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Student not found")

    entry = LedgerEntry(
        student_id=payload.student_id,
        entry_type=LedgerEntryType.debit,
        amount=payload.amount,
        description=payload.description,
        reference_type="fee_charge",
    )
    session.add(entry)
    await session.commit()
    await log_event(
        session=session,
        action="charge",
        entity_type="fee",
        entity_id=entry.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return {"status": "ok"}


@router.post("/payments", response_model=FeePaymentOut, status_code=status.HTTP_201_CREATED)
async def record_payment(
    payload: FeePaymentCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.finance)),
) -> FeePaymentOut:
    student = await session.execute(select(Student).where(Student.id == payload.student_id))
    if not student.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Student not found")

    payment = FeePayment(
        student_id=payload.student_id,
        amount=payload.amount,
        method=payload.method,
        paid_at=datetime.now(timezone.utc),
        installment_no=payload.installment_no,
        receipt_no=_receipt_no(payload.student_id),
    )
    session.add(payment)
    await session.flush()

    ledger = LedgerEntry(
        student_id=payload.student_id,
        entry_type=LedgerEntryType.credit,
        amount=payload.amount,
        description=f"Payment {payment.receipt_no}",
        reference_type="payment",
        reference_id=payment.id,
    )
    session.add(ledger)
    await session.commit()
    await session.refresh(payment)
    await log_event(
        session=session,
        action="payment",
        entity_type="fee",
        entity_id=payment.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return payment


@router.post("/scholarships", response_model=ScholarshipOut, status_code=status.HTTP_201_CREATED)
async def award_scholarship(
    payload: ScholarshipCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.finance)),
) -> ScholarshipOut:
    student = await session.execute(select(Student).where(Student.id == payload.student_id))
    if not student.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Student not found")

    scholarship = Scholarship(
        student_id=payload.student_id,
        amount=payload.amount,
        description=payload.description,
    )
    session.add(scholarship)
    await session.flush()

    ledger = LedgerEntry(
        student_id=payload.student_id,
        entry_type=LedgerEntryType.credit,
        amount=payload.amount,
        description=f"Scholarship {scholarship.id}",
        reference_type="scholarship",
        reference_id=scholarship.id,
    )
    session.add(ledger)
    await session.commit()
    await session.refresh(scholarship)
    await log_event(
        session=session,
        action="scholarship",
        entity_type="fee",
        entity_id=scholarship.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return scholarship


@router.get("/students/{student_id}/payments", response_model=list[FeePaymentOut])
async def list_payments(
    student_id: int,
    session: AsyncSession = Depends(get_session),
) -> list[FeePaymentOut]:
    result = await session.execute(select(FeePayment).where(FeePayment.student_id == student_id))
    return list(result.scalars().all())


@router.get("/students/{student_id}/ledger", response_model=list[LedgerEntryOut])
async def list_ledger(
    student_id: int,
    session: AsyncSession = Depends(get_session),
) -> list[LedgerEntryOut]:
    result = await session.execute(select(LedgerEntry).where(LedgerEntry.student_id == student_id))
    return list(result.scalars().all())


@router.patch("/payments/{payment_id}", response_model=FeePaymentOut)
async def update_payment(
    payment_id: int,
    payload: FeePaymentUpdate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.finance)),
) -> FeePaymentOut:
    result = await session.execute(select(FeePayment).where(FeePayment.id == payment_id))
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(payment, field, value)

    ledger_result = await session.execute(
        select(LedgerEntry).where(
            LedgerEntry.reference_type == "payment",
            LedgerEntry.reference_id == payment.id,
        )
    )
    ledger_entry = ledger_result.scalar_one_or_none()
    if ledger_entry and payload.amount is not None:
        ledger_entry.amount = payload.amount
        ledger_entry.description = f"Payment {payment.receipt_no}"

    await session.commit()
    await session.refresh(payment)
    await log_event(
        session=session,
        action="update",
        entity_type="fee_payment",
        entity_id=payment.id,
        user_id=current_user.id,
        request=request,
        detail=data,
    )
    return payment


@router.get("/payments/{payment_id}/receipt")
async def download_receipt(
    payment_id: int,
    session: AsyncSession = Depends(get_session),
) -> Response:
    result = await session.execute(select(FeePayment).where(FeePayment.id == payment_id))
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    content = (
        f"Receipt No: {payment.receipt_no}\n"
        f"Student ID: {payment.student_id}\n"
        f"Amount: {payment.amount}\n"
        f"Method: {payment.method}\n"
        f"Paid At: {payment.paid_at.isoformat()}\n"
    )
    headers = {"Content-Disposition": f"attachment; filename={payment.receipt_no}.txt"}
    return Response(content=content, media_type="text/plain", headers=headers)


@router.get("/students/{student_id}/summary", response_model=FeeSummaryOut)
async def student_fee_summary(
    student_id: int, session: AsyncSession = Depends(get_session)
) -> FeeSummaryOut:
    summary = await fee_summary(session, student_id)
    return FeeSummaryOut(student_id=student_id, **summary)
