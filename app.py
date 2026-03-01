import streamlit as st
import pandas as pd
from PIL import Image
from checker import check_invoice
from payout import generate_payout
import base64

# ----------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------
st.set_page_config(
    page_title="LOGIBACK",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------------
# CUSTOM CSS
# ----------------------------------------------------------
st.markdown("""
<style>

html, body, [class*="css"]  {
    font-family: 'Inter', sans-serif;
}

/* Fade-in */
.fade-in {
    animation: fadeIn 0.8s ease-in-out forwards;
}
@keyframes fadeIn { from {opacity: 0;} to {opacity: 1;} }

/* Card */
.card {
    padding: 20px;
    background-color: #FFFFFF;
    border-radius: 14px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.06);
    margin-bottom: 25px;
}

/* Buttons */
.stButton button, .stDownloadButton button {
    background-color: #0052CC !important;
    color: white !important;
    border-radius: 10px !important;
    padding: 10px 18px !important;
}
.stButton button:hover, .stDownloadButton button:hover {
    background-color: #003D99 !important;
}

/* Floating animation */
@keyframes floatAnim {
    0% {transform: translateY(0px);}
    50% {transform: translateY(-8px);}
    100% {transform: translateY(0px);}
}

</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------
# LOAD LOGO SAFELY
# ----------------------------------------------------------
try:
    logo = Image.open("logiback logo.png")
except:
    logo = None

# ----------------------------------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------------------------------
if logo:
    st.sidebar.image(logo, width=140)
else:
    st.sidebar.markdown("### LOGIBACK")

page = st.sidebar.radio("Navigation", ["Home", "Upload & Audit"])

# ----------------------------------------------------------
# HOME PAGE
# ----------------------------------------------------------
if page == "Home":

    st.markdown("<div class='fade-in'>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.6, 3.5])

    with col1:
        if logo:
            st.markdown("""
                <div style="background-color:#F0F2F6; padding:20px; 
                border-radius:14px; width:260px;
                box-shadow:0px 4px 10px rgba(0,0,0,0.08);
                animation: floatAnim 3s ease-in-out infinite;">
            """, unsafe_allow_html=True)

            st.image(logo, width=280)
            st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <h1 style='font-size:52px; font-weight:700; margin-bottom:0;'>LOGIBACK</h1>
            <h3 style='color:#5A5A5A; margin-top:0;'>AI-Powered Logistics Billing Auditor</h3>
            <p style='color:#777; font-size:17px; line-height:1.6; margin-top:-8px;'>
                LOGIBACK detects overcharges, wrong weight slabs, duplicate entries, 
                rate mismatches, and non-contracted surcharges — instantly.
                Recover hidden losses and generate verified payout reports in seconds.
            </p>
            <br>
            <h4>➡ Select “Upload & Audit” from the sidebar to begin.</h4>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------------------------------------
# UPLOAD & AUDIT PAGE
# ----------------------------------------------------------
if page == "Upload & Audit":

    st.title("📦 LOGIBACK — Billing Audit Tool")
    st.markdown("Upload your invoice and contract below to start the audit.")

    st.markdown("---")

    invoice_file = st.file_uploader("📄 Upload Invoice Excel File", type=["xlsx"])
    contract_file = st.file_uploader("📘 Upload Contract Ratecard", type=["xlsx"])

    st.markdown("---")

    if invoice_file and contract_file:

        # -------------------- PREVIEW --------------------
        st.subheader("📄 Invoice Preview")

        invoice_df = pd.read_excel(invoice_file)

        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.dataframe(invoice_df, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # -------------------- RUN CHECKER --------------------
        st.subheader("🔍 Running Audit...")

        errors_df, summary = check_invoice(invoice_df, contract_file)

        # KPI CARDS
        c1, c2, c3 = st.columns(3)
        c1.metric("💰 Total Billed", f"₹{summary['billed']}")
        c2.metric("🧮 Verified Amount", f"₹{summary['verified']}")
        c3.metric("⚠️ Total Overcharge", f"₹{summary['overcharge']}")

        st.markdown("---")

        # -------------------- ERROR TABLE --------------------
        st.subheader("❗ Billing Discrepancies Found")

        st.markdown("<div class='card'>", unsafe_allow_html=True)

        if len(errors_df) == 0:
            st.success("🎉 No errors found! Everything matches the contract.")
        else:
            st.warning(f"⚠️ {len(errors_df)} issues detected")
            st.dataframe(errors_df, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # -------------------- CHARTS SECTION --------------------
        if len(errors_df) > 0:
            st.subheader("📊 Error Insights & Visualization")

            error_counts = errors_df["Error Type"].value_counts()
            error_amounts = errors_df.groupby("Error Type")["Difference"].sum().abs()

            chart1, chart2 = st.columns(2)

            import matplotlib.pyplot as plt

            # PIE CHART
            with chart1:
                fig1, ax1 = plt.subplots()
                ax1.pie(
                    error_counts.values,
                    labels=error_counts.index,
                    autopct="%1.1f%%",
                    startangle=90
                )
                ax1.axis("equal")
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.pyplot(fig1)
                st.markdown("</div>", unsafe_allow_html=True)

            # BAR CHART
            with chart2:
                fig2, ax2 = plt.subplots()
                ax2.bar(error_amounts.index, error_amounts.values)
                ax2.set_ylabel("Total Overcharge (₹)")
                ax2.set_xticklabels(error_amounts.index, rotation=45, ha="right")
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.pyplot(fig2)
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("---")

        # -------------------- PAYOUT SECTION --------------------
        st.subheader("📥 Verified Payout Report")

        payout_df = generate_payout(invoice_df, errors_df)

        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.dataframe(payout_df, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        payout_df.to_excel("verified_payout.xlsx", index=False)

        with open("verified_payout.xlsx", "rb") as f:
            st.download_button(
                label="⬇ Download Verified Payout File",
                data=f,
                file_name="verified_payout.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        st.success("✅ Verified payout file generated successfully!")

    else:
        st.info("👉 Upload both invoice & contract files to begin.")