from pydantic import BaseModel
from typing import Optional
from enum import Enum


class CheckStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARNING = "WARNING"


class ComplianceStatus(str, Enum):
    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON_COMPLIANT"
    PARTIAL = "PARTIAL"


class ValidationCheck(BaseModel):
    rule: str
    status: CheckStatus
    detail: str


class ExtractedInvoice(BaseModel):
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    uuid: Optional[str] = None
    seller_name: Optional[str] = None
    seller_address: Optional[str] = None
    seller_vat_number: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_address: Optional[str] = None
    buyer_vat_number: Optional[str] = None
    subtotal_excl_vat: Optional[float] = None
    vat_rate: Optional[float] = None
    vat_amount: Optional[float] = None
    total_incl_vat: Optional[float] = None
    qr_code_present: Optional[bool] = None
    invoice_type: Optional[str] = None


class ComplianceReport(BaseModel):
    invoice_id: str
    invoice_date: Optional[str]
    compliance_status: ComplianceStatus
    score: str
    passed: int
    total: int
    validations: list[ValidationCheck]
    summary: str


class PipelineState(BaseModel):
    raw_text: str = ""
    extracted: Optional[ExtractedInvoice] = None
    validations: list[ValidationCheck] = []
    report: Optional[ComplianceReport] = None
    error: Optional[str] = None