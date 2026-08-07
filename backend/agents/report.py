from models.schemas import PipelineState, ComplianceReport, ComplianceStatus, CheckStatus


def report_agent(state: PipelineState) -> PipelineState:
    if state.error:
        return state

    checks = state.validations
    extracted = state.extracted

    passed = sum(1 for c in checks if c.status == CheckStatus.PASS)
    total = len(checks)
    failed = [c for c in checks if c.status == CheckStatus.FAIL]

    if passed == total:
        compliance_status = ComplianceStatus.COMPLIANT
    elif passed == 0:
        compliance_status = ComplianceStatus.NON_COMPLIANT
    elif passed / total >= 0.7:
        compliance_status = ComplianceStatus.PARTIAL
    else:
        compliance_status = ComplianceStatus.NON_COMPLIANT

    if compliance_status == ComplianceStatus.COMPLIANT:
        summary = "This invoice passes all ZATCA compliance checks and is ready for Fatoora submission."
    else:
        failed_rules = ", ".join(c.rule.lower() for c in failed)
        summary = (
            f"This invoice fails ZATCA Phase 2 compliance. "
            f"Critical issues: {failed_rules}. "
            f"Resolve all failed checks before submitting to the Fatoora platform."
        )

    state.report = ComplianceReport(
        invoice_id=extracted.invoice_number or "UNKNOWN",
        invoice_date=extracted.invoice_date,
        compliance_status=compliance_status,
        score=f"{passed}/{total} checks passed",
        passed=passed,
        total=total,
        validations=checks,
        summary=summary,
    )

    return state