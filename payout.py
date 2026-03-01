import pandas as pd

def generate_payout(invoice_df, errors_df):
    invoice_df = invoice_df.copy()
    errors_df = errors_df.copy()

    # Rename columns so merge works
    invoice_df = invoice_df.rename(columns={"AWB No": "AWB"})
    
    # Merge invoice + errors
    merged = invoice_df.merge(errors_df, on="AWB", how="left")

    # If Expected is missing, no mismatch → use billed forward charge
    merged["Verified Forward Charge"] = merged["Expected"].fillna(merged["Forward Charge"])

    # New final amount
    merged["Verified Total"] = (
        merged["Verified Forward Charge"]
        + merged["COD Fee"]
        + merged["RTO Charge"]
        + merged["Other Surcharge"]
    )

    return merged[[
        "AWB",
        "Forward Charge",
        "Verified Forward Charge",
        "TOTAL",
        "Verified Total",
        "Error Type",
        "Difference"
    ]]
    