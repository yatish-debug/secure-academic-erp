from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.fee import LedgerEntry, LedgerEntryType


async def fee_summary(session: AsyncSession, student_id: int) -> dict[str, float]:
    debit_q = select(func.coalesce(func.sum(LedgerEntry.amount), 0)).where(
        LedgerEntry.student_id == student_id,
        LedgerEntry.entry_type == LedgerEntryType.debit,
    )
    credit_q = select(func.coalesce(func.sum(LedgerEntry.amount), 0)).where(
        LedgerEntry.student_id == student_id,
        LedgerEntry.entry_type == LedgerEntryType.credit,
    )
    total_debits = (await session.execute(debit_q)).scalar_one()
    total_credits = (await session.execute(credit_q)).scalar_one()
    balance = float(total_debits) - float(total_credits)
    return {
        "balance": float(balance),
        "total_debits": float(total_debits),
        "total_credits": float(total_credits),
    }