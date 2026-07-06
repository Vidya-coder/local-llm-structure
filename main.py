from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re

app = FastAPI()


class InvoiceRequest(BaseModel):
    text: str


class InvoiceResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


@app.post("/extract", response_model=InvoiceResponse)
def extract(req: InvoiceRequest):

    if not req.text.strip():
        raise HTTPException(status_code=422, detail="Empty input")

    text = req.text

    # Currency
    currency_match = re.search(r"\b(USD|EUR|GBP)\b", text, re.IGNORECASE)
    currency = currency_match.group(1).upper() if currency_match else ""

    # Date
    date_match = re.search(r"2026-\d{2}-\d{2}", text)
    date = date_match.group(0) if date_match else ""

    # Amount
    amount = 0.0
    if currency_match:
        amount_match = re.search(
            rf"{currency}\s*([0-9]+(?:\.[0-9]+)?)",
            text,
            re.IGNORECASE,
        )
        if amount_match:
            amount = float(amount_match.group(1))

    if amount == 0:
        amount_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", text)
        if amount_match:
            amount = float(amount_match.group(1))

    # Vendor
    vendor = ""

    vendor_patterns = [
        r"Vendor[:\s]*(.+)",
        r"Vendor Name[:\s]*(.+)",
        r"From[:\s]*(.+)",
    ]

    for pattern in vendor_patterns:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            vendor = m.group(1).split("\n")[0].strip()
            break

    if not vendor:
        for line in text.splitlines():
            if (
                currency not in line
                and "2026-" not in line
                and len(line.strip()) > 3
            ):
                vendor = line.strip()
                break

    return InvoiceResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date,
    )