import pandas as pd

def load_invoice(filepath="dataset.xlsx"):
    df = pd.read_excel(filepath)

    records = []

    for _, row in df.iterrows():
        item = {
            "awb": row["AWB No"],
            "date": str(row["Date"]),
            "origin": int(row["Origin Pincode"]),
            "destination": int(row["Dest Pincode"]),
            "actual_weight": float(row["Actual Weight (kg)"]),
            "charged_weight": float(row["Charged Weight (kg)"]),
            "zone": row["Zone"],
            "charges": {
                "forward": float(row["Forward Charge"]),
                "cod": float(row["COD Fee"]),
                "rto": float(row["RTO Charge"]),
                "other": float(row["Other Surcharge"])
            },
            "total": float(row["TOTAL"])
        }

        records.append(item)

    return records


if __name__ == "__main__":
    data = load_invoice()
    print(data)

    