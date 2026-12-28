import csv
from pathlib import Path


def load_records(csv_path: str = "data/source.csv") -> list[dict]:
    path = Path(csv_path)
    records = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(
                {
                    "transaction_id": int(row["Transaction ID"]),
                    "date": row["Date"],
                    "month": row["Date"][:7],  # YYYY-MM
                    "customer_id": row["Customer ID"],
                    "gender": row["Gender"],
                    "age": int(row["Age"]),
                    "category": row["Product Category"],
                    "quantity": int(row["Quantity"]),
                    "price": float(row["Price per Unit"]),
                    "total_amount": float(row["Total Amount"]),
                }
            )
    return records