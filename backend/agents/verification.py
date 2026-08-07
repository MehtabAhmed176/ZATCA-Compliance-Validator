import json
import anthropic
from models.schemas import PipelineState, ExtractedInvoice

client = anthropic.Anthropic()

VERIFICATION_PROMPT = """
You are a strict fact-checker for invoice data extraction.

Below is the original invoice text and a set of extracted fields.
Your job is to verify each extracted field actually appears explicitly in the invoice text.

Rules:
- If the value is clearly present in the text, keep it as-is
- If the value was guessed, inferred, or cannot be found verbatim in the text, replace it with null
- Numbers may appear formatted differently (e.g. "69,000" matches 69000.00) — that is fine
- Do not add any explanation — return ONLY a valid JSON object with the same keys

EXTRACTED FIELDS:
{extracted}

ORIGINAL INVOICE TEXT:
{invoice_text}
"""


def verification_agent(state: PipelineState) -> PipelineState:
    if state.error:
        return state

    try:
        extracted_dict = state.extracted.model_dump()

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": VERIFICATION_PROMPT.format(
                        extracted=json.dumps(extracted_dict, indent=2),
                        invoice_text=state.raw_text[:3000],
                    ),
                }
            ],
        )

        raw = response.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        verified_data = json.loads(raw)
        state.extracted = ExtractedInvoice(**verified_data)
        return state

    except Exception as e:
        # Verification failure is non-fatal — we continue with original extraction
        return state