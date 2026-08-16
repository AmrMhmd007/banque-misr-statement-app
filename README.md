# Banque Misr Statement System

A Streamlit app (in Arabic) for tracking operations and generating PDF receipts/statements styled after Banque Misr, built with `reportlab` for PDF generation and Arabic text shaping via `arabic-reshaper` and `python-bidi`.

## Features

- Browse operations loaded from `data.xlsx`
- View operation details (company, value, execution period, status, notes, etc.)
- Attach and preview supporting documents (PDF, JPG, PNG) per operation
- Generate a branded PDF receipt/invoice for the selected operation

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

Make sure `data.xlsx` (operations data) and `banque_misr_logo.png` are present in the project root — they're already included here.

## Notes

- Uploaded documents are stored under `uploads/<operation_name>/` at runtime and are not tracked in this repository.
- For proper Arabic rendering in generated PDFs, an `arial.ttf` (or similar Arabic-capable) font file should be placed in the project root; without it, the app falls back to Helvetica.
