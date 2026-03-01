import pandas as pd

def check_invoice(invoice_df, contract_file):
    # Normalize invoice column names (so we can refer cleanly)
    invoice_df = invoice_df.rename(columns={"AWB No": "AWB"})

    # Load contract rate card
    rate_card = pd.read_excel(contract_file, sheet_name="Rate_Card")

    errors = []
    billed_total = invoice_df["TOTAL"].sum()
    verified_total = 0

    # Process each shipment row
    for _, row in invoice_df.iterrows():
        awb = row["AWB"]
        weight = row["Charged Weight (kg)"]
        zone = row["Zone"]
        billed_forward = row["Forward Charge"]

        # Select correct slab
        if weight <= 0.5:
            expected_forward = rate_card.iloc[0][zone]
        elif weight <= 1:
            expected_forward = rate_card.iloc[1][zone]
        else:
            extra_units = (weight - 1) / 0.5
            expected_forward = rate_card.iloc[1][zone] + (extra_units * 20)

        # Compare billed vs expected
        if billed_forward != expected_forward:
            errors.append({
                "AWB": awb,
                "Error Type": "Forward Charge Mismatch",
                "Billed": billed_forward,
                "Expected": expected_forward,
                "Difference": expected_forward - billed_forward
            })

        verified_total += expected_forward

    # Summary for Streamlit metrics
    summary = {
        "billed": billed_total,
        "verified": verified_total,
        "overcharge": verified_total - billed_total
    }

    # Return errors as DataFrame
    return pd.DataFrame(errors), summary
    