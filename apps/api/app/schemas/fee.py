from datetime import datetime

from app.models.fee import LedgerEntryType
from app.schemas.base import SchemaBase


class FeeStructureCreate(SchemaBase):
    department_id: int
    program: str | None = None
    semester: int = 1
    amount_total: float
    currency: str = "INR"


class FeeStructureOut(SchemaBase):
    id: int
    department_id: int
    program: str | None = None
    semester: int
    amount_total: float
    currency: str


class FeePaymentCreate(SchemaBase):
    student_id: int
    amount: float
    method: str
    installment_no: int | None = None


class FeeChargeCreate(SchemaBase):
    student_id: int
    amount: float
    description: str


class FeePaymentOut(SchemaBase):
    id: int
    student_id: int
    amount: float
    method: str
    paid_at: datetime
    installment_no: int | None = None
    receipt_no: str


class FeePaymentUpdate(SchemaBase):
    amount: float | None = None
    method: str | None = None
    installment_no: int | None = None


class LedgerEntryOut(SchemaBase):
    id: int
    student_id: int
    entry_type: LedgerEntryType
    amount: float
    description: str


class ScholarshipCreate(SchemaBase):
    student_id: int
    amount: float
    description: str


class ScholarshipOut(SchemaBase):
    id: int
    student_id: int
    amount: float
    description: str


class FeeSummaryOut(SchemaBase):
    student_id: int
    balance: float
    total_debits: float
    total_credits: float
