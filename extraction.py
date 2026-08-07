import json
import anthropic
from models.schemas import PipelineState, ExtractedInvoice

client = anthropic.Anthropic()

EXTRACTION_PROMPT = """
You are a document extraction specialist. Extract structured data from the invoice text below.

Return ONLY a valid JSON object with these exact keys. Use null for any missing fields.
Do not include any explanation or markdown — raw JSON only.

{{
  "invoice_number": string or null,
  "invoice_date": string or null (format: YYYY-MM-DD if possible),
  "uuid": string or null,
  "seller_name": string or null,
  "seller_address": string or null,
  "seller_vat_number": string or null,
  "buyer_name": string or null,
  "buyer_address": string or null,
  "buyer_vat_number": string or null,
  "subtotal_excl_vat": number or null,
  "vat_rate": number or null (as a percentage, e.g. 15 not 0.15),
  "vat_amount": number or null,
  "total_incl_vat": number or null,
  "qr_code_present": boolean or null (true if a QR code is explicitly mentioned or present),
  "invoice_type": string or null (e.g. "Standard Tax Invoice", "Simplified Tax Invoice")
}}

INVOICE TEXT:
{invoice_text}
"""


def extraction_agent(state: PipelineState) -> PipelineState:
    if state.error:
        return state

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
        # Strip markdown fences if model wraps in them
        if raw_json.startswith("```"):
            raw_json = raw_json.split("```")[1]
            if raw_json.startswith("json"):
                raw_json = raw_json[4:]
        raw_json = raw_json.strip()

        data = json.loads(raw_json)
        state.extracted = ExtractedInvoice(**data)
        return state

    except json.JSONDecodeError as e:
        state.error = f"Extraction produced invalid JSON: {str(e)}"
        return state
    except Exception as e:
        state.error = f"Extraction failed: {str(e)}"
        return state
