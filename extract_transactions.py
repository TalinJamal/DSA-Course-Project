
import pdfplumber
import pandas as pd
import re
from pathlib import Path
from datetime import datetime

RAW_FOLDER = Path("raw_data")
OUTPUT_FOLDER = Path("processed_data")

OUTPUT_FOLDER.mkdir(exist_ok=True)

transactions = []

pattern = re.compile(
    r"^(\d{2}/\d{2})\s+"
    r"(\d{2}/\d{2})\s+"
    r"(\d+)\s+"
    r"([A-Z]{3})\s+"
    r"(.+?)\s+"
    r"([\d,]+\.\d{2})\s+([DC])$"
)

amount_pattern = re.compile(
    r"TRX\.\s*AMOUNT\s*:\s*([\d,]+\.\d{2})"
)

pdf_files = sorted(RAW_FOLDER.glob("*.pdf"))

for pdf_file in pdf_files:

    print(f"Processing: {pdf_file.name}")

    # Get the statement date from the filename
    statement_date = datetime.strptime(
        pdf_file.stem.replace("Statement", ""),
        "%Y_%m_%d"
    )

    with pdfplumber.open(pdf_file) as pdf:

        for page in pdf.pages:

            text = page.extract_text()

            if not text:
                continue

            lines = text.splitlines()

            for i, line in enumerate(lines):

                match = pattern.match(line.strip())

                if not match:
                    continue

                purchase_date = match.group(1)
                currency = match.group(4)
                merchant = match.group(5).strip()
                amount_usd = float(
                    match.group(6).replace(",", "")
                )
                transaction_type = match.group(7)

                # Keep debit transactions in TRY
                if transaction_type != "D" or currency != "TRY":
                    continue

                # Extract original transaction amount
                if i + 1 >= len(lines):
                    continue

                amount_match = amount_pattern.search(
                    lines[i + 1]
                )

                if not amount_match:
                    continue

                amount_try = float(
                    amount_match.group(1).replace(",", "")
                )

                day, month = map(int, purchase_date.split("/"))

                year = statement_date.year

                # Handle December-January transitions
                if month > statement_date.month:
                    year -= 1

                date = datetime(year, month, day)

                transactions.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "merchant": merchant,
                    "currency": currency,
                    "amount_try": amount_try,
                    "amount_usd": amount_usd
                })

# Create the dataset
df = pd.DataFrame(
    transactions,
    columns=[
        "date",
        "merchant",
        "currency",
        "amount_try",
        "amount_usd"
    ]
)

df = df.sort_values("date").reset_index(drop=True)

# Save the dataset
output_file = OUTPUT_FOLDER / "transactions.csv"

df.to_csv(output_file, index=False)

print("\nExtraction complete!")
print(f"PDF files processed: {len(pdf_files)}")
print(f"Total transactions: {len(df)}")
print(f"Dataset saved to: {output_file}")
