from models.schemas import PipelineState, ValidationCheck, CheckStatus

EXPECTED_VAT_RATE = 15.0
VAT_NUMBER_LENGTH = 15
VAT_TOLERANCE = 0.10  # SAR tolerance for floating point rounding


def _check_seller_vat(extracted) -> ValidationCheck:
    vat = extracted.seller_vat_number
    if not vat:
        return ValidationCheck(
            rule="Seller VAT registration number",
            status=CheckStatus.FAIL,
            detail="Missing. Seller VAT number is mandatory on all ZATCA invoices.",
        )
    if len(vat.replace(" ", "")) != VAT_NUMBER_LENGTH or not vat.replace(" ", "").isdigit():
        return ValidationCheck(
            rule="Seller VAT registration number",
            status=CheckStatus.FAIL,
            detail=f"Invalid format: '{vat}'. Must be exactly 15 digits.",
        )
    return ValidationCheck(
        rule="Seller VAT registration number",
        status=CheckStatus.PASS,
        detail=f"{vat} is present and correctly formatted (15 digits).",
    )


def _check_buyer_vat(extracted) -> ValidationCheck:
    vat = extracted.buyer_vat_number
    if not vat:
        return ValidationCheck(
            rule="Buyer VAT registration number",
            status=CheckStatus.FAIL,
            detail="Missing. Required for B2B standard tax invoices — blocks buyer's input VAT recovery.",
        )
    if len(vat.replace(" ", "")) != VAT_NUMBER_LENGTH or not vat.replace(" ", "").isdigit():
        return ValidationCheck(
            rule="Buyer VAT registration number",
            status=CheckStatus.FAIL,
            detail=f"Invalid format: '{vat}'. Must be exactly 15 digits.",
        )
    return ValidationCheck(
        rule="Buyer VAT registration number",
        status=CheckStatus.PASS,
        detail=f"{vat} is present and correctly formatted.",
    )


def _check_uuid(extracted) -> ValidationCheck:
    if not extracted.uuid:
        return ValidationCheck(
            rule="UUID",
            status=CheckStatus.FAIL,
            detail="Missing. Every ZATCA invoice must have a Universally Unique Identifier for Fatoora clearance.",
        )
    return ValidationCheck(
        rule="UUID",
        status=CheckStatus.PASS,
        detail=f"UUID present: {extracted.uuid}",
    )


def _check_qr_code(extracted) -> ValidationCheck:
    if not extracted.qr_code_present:
        return ValidationCheck(
            rule="QR code",
            status=CheckStatus.FAIL,
            detail="Missing. Mandatory for Phase 2 B2B invoices submitted to the Fatoora platform.",
        )
    return ValidationCheck(
        rule="QR code",
        status=CheckStatus.PASS,
        detail="QR code is present on the invoice.",
    )


def _check_vat_calculation(extracted) -> ValidationCheck:
    subtotal = extracted.subtotal_excl_vat
    declared_vat = extracted.vat_amount

    if subtotal is None or declared_vat is None:
        return ValidationCheck(
            rule="VAT calculation accuracy",
            status=CheckStatus.WARNING,
            detail="Could not verify VAT calculation — subtotal or VAT amount not found in the document.",
        )

    expected_vat = round(subtotal * (EXPECTED_VAT_RATE / 100), 2)
    discrepancy = abs(declared_vat - expected_vat)

    if discrepancy > VAT_TOLERANCE:
        return ValidationCheck(
            rule="VAT calculation accuracy",
            status=CheckStatus.FAIL,
            detail=(
                f"Declared VAT is SAR {declared_vat:,.2f}. "
                f"Expected {EXPECTED_VAT_RATE}% of SAR {subtotal:,.2f} = SAR {expected_vat:,.2f}. "
                f"Discrepancy: SAR {discrepancy:,.2f}."
            ),
        )

    return ValidationCheck(
        rule="VAT calculation accuracy",
        status=CheckStatus.PASS,
        detail=f"VAT amount SAR {declared_vat:,.2f} is correct (15% of SAR {subtotal:,.2f}).",
    )


def _check_invoice_number(extracted) -> ValidationCheck:
    if not extracted.invoice_number:
        return ValidationCheck(
            rule="Invoice number",
            status=CheckStatus.FAIL,
            detail="Missing. A sequential invoice number is mandatory under ZATCA regulations.",
        )
    return ValidationCheck(
        rule="Invoice number",
        status=CheckStatus.PASS,
        detail=f"{extracted.invoice_number} is present.",
    )


def _check_invoice_date(extracted) -> ValidationCheck:
    if not extracted.invoice_date:
        return ValidationCheck(
            rule="Invoice date",
            status=CheckStatus.FAIL,
            detail="Missing. Invoice issue date is mandatory.",
        )
    return ValidationCheck(
        rule="Invoice date",
        status=CheckStatus.PASS,
        detail=f"Invoice date present: {extracted.invoice_date}.",
    )


def _check_seller_details(extracted) -> ValidationCheck:
    missing = []
    if not extracted.seller_name:
        missing.append("name")
    if not extracted.seller_address:
        missing.append("address")

    if missing:
        return ValidationCheck(
            rule="Seller name and address",
            status=CheckStatus.FAIL,
            detail=f"Seller {' and '.join(missing)} is missing. Both are mandatory.",
        )
    return ValidationCheck(
        rule="Seller name and address",
        status=CheckStatus.PASS,
        detail=f"{extracted.seller_name}, {extracted.seller_address} — present.",
    )


def validation_agent(state: PipelineState) -> PipelineState:
    if state.error:
        return state

    extracted = state.extracted
    checks = [
        _check_seller_vat(extracted),
        _check_buyer_vat(extracted),
        _check_uuid(extracted),
        _check_qr_code(extracted),
        _check_vat_calculation(extracted),
        _check_invoice_number(extracted),
        _check_invoice_date(extracted),
        _check_seller_details(extracted),
    ]

    state.validations = checks
    return state
