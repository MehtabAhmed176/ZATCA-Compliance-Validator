import fitz  # PyMuPDF
from models.schemas import PipelineState


def ingestion_agent(state: PipelineState) -> PipelineState:
    pdf_path = state.raw_text

    try:
        doc = fitz.open(pdf_path)
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text("text"))
        doc.close()

        full_text = "\n".join(pages_text).strip()

        if not full_text:
            state.error = "Could not extract text from PDF. The file may be scanned or image-based."
            return state

        state.raw_text = full_text
        return state

    except Exception as e:
        state.error = f"Ingestion failed: {str(e)}"
        return state