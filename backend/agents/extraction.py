import json
import anthropic
from models.schemas import PipelineState, ExtractedInvoice
from pydantic import ValidationError

client = anthropic.Anthropic()

MAX_RETRIES = 3

EXTRACTION_PROMPT = """
You are a document extraction specialist. Extract structured data from the invoice text below.

Return ONLY a valid JSON object with these exact keys. Use null for any missing fields.
Do not include any explanation or markdown — raw JSON only.

Rules:
- If a field is not clearly and explicitly present in the text, return null. Never infer or guess.
- For numbers, return only the numeric value without currency symbols or commas (e.g. 69000.00 not SAR 69,000)
- For qr_code_present, return true only if a QR code is explicitly mentioned or visible. Otherwise return false.
- For vat_rate, return the percentage as a number (e.g. 15 not 0.15)

{{
  "invoice_number": "string or null",
  "invoice_date": "string or null (format: YYYY-MM-DD if possible)",
  "uuid": "string or null",
  "seller_name": "string or null",
  "seller_address": "string or null",
  "seller_vat_number": "string or null",
  "buyer_name": "string or null",
  "buyer_address": "string or null",
  "buyer_vat_number": "string or null",
  "subtotal_excl_vat": "number or null",
  "vat_rate": "number or null",
  "vat_amount": "number or null",
  "total_incl_vat": "number or null",
  "qr_code_present": "boolean or null",
  "invoice_type": "string or null"
}}

INVOICE TEXT:
{invoice_text}
"""


def _parse_response(raw: str) -> ExtractedInvoice:
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    data = json.loads(raw)
    return ExtractedInvoice(**data)


def extraction_agent(state: PipelineState) -> PipelineState:
    if state.error:
        return state

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=1000,
                messages=[
                    {
                        "role": "user",
                        "content": EXTRACTION_PROMPT.format(invoice_text=state.raw_text),
                    }
                ],
            )

            raw_json = response.content[0].text.strip()
            state.extracted = _parse_response(raw_json)
            return state

        except json.JSONDecodeError as e:
            last_error = f"Invalid JSON on attempt {attempt}: {str(e)}"
        except ValidationError as e:
            last_error = f"Schema validation failed on attempt {attempt}: {str(e)}"
        except Exception as e:
            last_error = f"Extraction failed on attempt {attempt}: {str(e)}"

    state.error = f"Extraction failed after {MAX_RETRIES} attempts. Last error: {last_error}"
    return state