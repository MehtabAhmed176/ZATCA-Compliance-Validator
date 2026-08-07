import os
import tempfile
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from graph.pipeline import pipeline
from models.schemas import PipelineState, ComplianceReport

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok", "service": "ZATCA Compliance API"}


@router.post("/validate", response_model=ComplianceReport)
async def validate_invoice(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        contents = await file.read()
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        initial_state = PipelineState(raw_text=tmp_path)
        raw_result = pipeline.invoke(initial_state)

        # LangGraph returns a dict, convert it back to PipelineState
        result = PipelineState(**raw_result)

        if result.error:
            raise HTTPException(status_code=422, detail=result.error)

        return JSONResponse(content=result.report.model_dump())

    finally:
        os.unlink(tmp_path)