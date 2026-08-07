import anthropic
from models.schemas import PipelineState

client = anthropic.Anthropic()

RELEVANCE_PROMPT = """
You are a document classifier. Read the text below and determine if it is a commercial invoice or tax invoice.

Answer with ONLY one word — either "yes" or "no". No explanation, no punctuation, nothing else.

A document qualifies as an invoice if it contains:
- A seller and buyer
- Line items or services with amounts
- A total amount
- Any mention of VAT, tax, or payment terms

DOCUMENT TEXT:
{text}
"""


def relevance_check_agent(state: PipelineState) -> PipelineState:
    if state.error:
        return state

    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=10,
            messages=[
                {
                    "role": "user",
                    "content": RELEVANCE_PROMPT.format(text=state.raw_text[:2000]),
                }
            ],
        )

        answer = response.content[0].text.strip().lower()

        if answer != "yes":
            state.error = "The uploaded document does not appear to be an invoice. Please upload a valid tax or commercial invoice."
            return state

        return state

    except Exception as e:
        state.error = f"Relevance check failed: {str(e)}"
        return state