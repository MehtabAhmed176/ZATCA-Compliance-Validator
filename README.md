# ZATCA Compliance Validator

<p align="center">
  <b>A multi-agent AI system that validates Saudi Arabian e-invoices against ZATCA Phase 2 / Fatoora regulations.</b>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black">
  <img alt="LangGraph" src="https://img.shields.io/badge/LangGraph-0.2-1C3C3C">
  <img alt="Claude AI" src="https://img.shields.io/badge/Claude-Sonnet%204.6-D97757?logo=anthropic&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-yellow.svg">
</p>

---

## Overview

Saudi Arabia's Zakat, Tax and Customs Authority (ZATCA) is rolling out **e-invoicing (Fatoorah)** in waves as part of the Kingdom's **Vision 2030** digitization agenda. Phase 2 ("Integration Phase") requires invoices to carry specific structured fields — VAT numbers, a cryptographic UUID, a QR code, and correctly computed tax amounts — and to be cleared through ZATCA's systems before they're considered valid.

Manually checking invoices against these rules is slow and error-prone, especially at scale. **ZATCA Compliance Validator** automates this: upload a PDF invoice, and a pipeline of specialized AI agents extracts its data, verifies that data against the source document to prevent hallucination, and runs it through a deterministic rule engine to produce a compliance report with a score and a per-check breakdown.

This project was built as a portfolio piece to demonstrate a production-style **multi-agent LLM architecture** — combining LLM reasoning for unstructured extraction with deterministic validation for the parts of the system that must be trustworthy and auditable.

## Architecture

```mermaid
flowchart TD
    A[PDF Invoice Upload] --> B[Ingestion Agent]
    B -->|raw text| C[Relevance Check Agent]
    C -->|not an invoice| X[Reject]
    C -->|is an invoice| D[Extraction Agent]
    D -->|structured fields| E[Verification Agent]
    E -->|hallucination detected, retry ≤3| D
    E -->|verified fields| F[Validation Agent]
    F -->|rule engine results| G[Report Agent]
    G --> H[Compliance Report:<br/>score + per-check breakdown]
```

| Stage | Agent | Type | Responsibility |
|---|---|---|---|
| 1 | Ingestion | Deterministic | Extract raw text from the PDF via PyMuPDF |
| 2 | Relevance Check | LLM | Confirm the document is actually an invoice |
| 3 | Extraction | LLM | Extract structured fields into a Pydantic schema |
| 4 | Verification | LLM | Cross-check extracted fields against source text |
| 5 | Validation | Deterministic | Run extracted fields through ZATCA rule engine |
| 6 | Report | Deterministic | Assemble final score, breakdown, and summary |

## Screenshots

<p align="center">
  <img src="Docs/screenshot1.png" alt="Invoice upload screen" width="90%">
</p>

<p align="center">
  <img src="Docs/screenshot2.png" alt="Compliance report screen" width="90%">
</p>

## How It Works

1. **Ingestion Agent** — Opens the uploaded PDF with PyMuPDF and extracts raw text, laying the groundwork for everything downstream.
2. **Relevance Check Agent** — Before spending effort on extraction, an LLM call confirms the document actually looks like an invoice. Non-invoices are rejected immediately instead of flowing through the rest of the pipeline.
3. **Extraction Agent** — An LLM call pulls structured fields (invoice number, seller/buyer VAT numbers, amounts, UUID, QR code presence, etc.) out of the raw text and parses them into a Pydantic schema. If the schema fails to validate, the agent retries — up to 3 attempts.
4. **Verification Agent** — A second, independent LLM pass cross-checks every extracted field against the original source text. This catches hallucinated or misread values before they ever reach the rule engine, and can trigger a re-extraction if a field doesn't hold up.
5. **Validation Agent** — A deterministic rule engine (no LLM involved) checks the verified fields against ZATCA's Phase 2 requirements. This is the part of the system that determines compliance, so it's kept fully rule-based and auditable.
6. **Report Agent** — Assembles the validation results into a final compliance report: an overall score, a per-check pass/fail breakdown, and a human-readable summary.

This split — LLM agents for the messy, unstructured parts (reading a PDF, understanding whether text represents an invoice) and deterministic code for the parts that must be correct and explainable (the actual compliance decision) — is the core design choice of the system.

## ZATCA Checks Performed

| Check | Requirement |
|---|---|
| Seller VAT registration number | Must be present and exactly 15 digits |
| Buyer VAT registration number | Required for B2B invoices |
| UUID presence | Required for Fatoorah clearance |
| QR code presence | Mandatory under Phase 2 |
| VAT calculation accuracy | Tax amount must equal exactly 15% of subtotal |
| Invoice number | Must be present |
| Invoice date | Must be present |
| Seller name and address | Must be present |

## Guardrails

- **Retry logic** — extraction is retried up to 3 times if the LLM output fails schema validation
- **Pydantic schema validation** — every extraction attempt is validated against a strict schema before proceeding
- **Hallucination prevention** — a dedicated Verification Agent cross-checks every extracted field against the source text
- **Non-invoice rejection** — documents that aren't invoices are rejected by the Relevance Check Agent before the extraction pipeline runs, saving cost and avoiding nonsense output

## Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | FastAPI |
| Agent orchestration | LangGraph |
| LLM | Claude AI (`claude-sonnet-4-6`) |
| PDF parsing | PyMuPDF |
| Data validation | Pydantic |
| Frontend framework | React (Vite) |
| Containerization | Docker |

## Project Structure

```
zatca-compliance/
├── backend/
│   ├── agents/
│   │   ├── ingestion.py
│   │   ├── relevance_check.py
│   │   ├── extraction.py
│   │   ├── verification.py
│   │   ├── validation.py
│   │   └── report.py
│   ├── graph/
│   │   └── pipeline.py
│   ├── models/
│   │   └── schemas.py
│   ├── api/
│   │   └── routes.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadZone.jsx
│   │   │   └── ComplianceReport.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
└── docker-compose.yml
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- An [Anthropic API key](https://console.anthropic.com/)

### Backend

```bash
cd backend
pip install -r requirements.txt

# Add your Anthropic API key
cp .env.example .env
# then edit .env and set ANTHROPIC_API_KEY

python main.py
```

The backend runs on **http://localhost:8000**.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on **http://localhost:5173**.

Open the frontend, upload a PDF invoice, and the pipeline will run end-to-end, returning a compliance report with a score and per-check breakdown.

## Future Improvements

- **Arabic language support** — extract and validate invoices written in Arabic
- **Expanded ZATCA rule coverage** — additional Phase 2 checks beyond the current core set
- **PDF export** — download the compliance report as a shareable PDF
- **History page** — persist and browse previously validated invoices

## License

This project is licensed under the [MIT License](LICENSE).
