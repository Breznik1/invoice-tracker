import anthropic
import base64
import json
import os

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def extract_invoice(pdf_path: str) -> dict:
    with open(pdf_path, "rb") as f:
        pdf_data = base64.standard_b64encode(f.read()).decode("utf-8")

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": "application/pdf",
                        "data": pdf_data,
                    },
                },
                {
                    "type": "text",
                    "text": (
                        "Extract the following fields from this invoice and return as JSON only, no other text:\n"
                        "- invoice_number (string)\n"
                        "- vendor_name (string)\n"
                        "- invoice_date (MM/DD/YYYY)\n"
                        "- due_date (MM/DD/YYYY)\n"
                        "- project (string)\n"
                        "- description (brief summary, e.g. 'Site Safety Coordinator, May 1-31')\n"
                        "- hours (number or null)\n"
                        "- rate (number or null)\n"
                        "- amount (number)\n"
                        "- balance_due (number)"
                    ),
                },
            ],
        }],
    )

    raw = response.content[0].text.strip()
    # strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())
