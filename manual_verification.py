"""Simple OCR + manual verification panel for Streamlit.

The app only reads the document (OCR). The person then checks it by hand:
compares the extracted text with the original, ticks what matches, and
confirms on the official site. No automatic "genuine / fake" decision is made.
"""
from io import BytesIO
from pathlib import Path

import streamlit as st

OFFICIAL_LINKS = {
    "Aadhaar": ("UIDAI", "https://uidai.gov.in"),
    "PAN Card": ("Income Tax Department", "https://www.incometax.gov.in"),
    "Marksheet": ("VTU", "https://vtu.ac.in"),
    "Income Certificate": ("Seva Sindhu (download or track your own certificate)", "https://sevasindhu.karnataka.gov.in"),
    "Any government document": ("DigiLocker", "https://www.digilocker.gov.in"),
}

CHECKLIST = [
    "Name matches the original document",
    "Date of birth matches the original document",
    "Document number is read correctly",
    "Certificate number (RD number), if present, is visible and matches",
    "No digits or letters look misread (0/O, 1/l, 5/S)",
    "Dates, amounts and marks match the original",
    "Document looks complete (no cut-off or missing parts)",
]



def _preview(uploaded_file):
    """Show the uploaded document so it can be compared with the OCR text."""
    ext = Path(uploaded_file.name).suffix.lower()
    if ext in (".png", ".jpg", ".jpeg"):
        st.image(uploaded_file.getvalue(), caption="Original document", use_container_width=True)
    elif ext == ".pdf":
        try:
            import fitz
            pdf = fitz.open(stream=uploaded_file.getvalue(), filetype="pdf")
            pix = pdf[0].get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
            st.image(pix.tobytes("png"), caption="Original document (page 1)", use_container_width=True)
            pdf.close()
        except Exception:
            st.caption("Preview not available for this PDF.")


def render_manual_verification(extract_text_function):
    with st.expander("🧾 Document Verification (manual review)", expanded=False):
        st.write(
            "Upload a document. The app reads it with OCR, and you check the "
            "result by hand against the original."
        )

        uploaded_file = st.file_uploader(
            "Upload PDF or image",
            type=["pdf", "png", "jpg", "jpeg"],
            key="manual_verify_upload",
        )

        if uploaded_file is not None and st.button("Read document (OCR)", key="manual_verify_ocr"):
            try:
                st.session_state["manual_text"] = extract_text_function(
                    uploaded_file.name, uploaded_file.getvalue()
                )
                st.session_state["manual_file"] = uploaded_file.name
            except Exception as error:
                st.error(f"OCR failed: {error}")

        if uploaded_file is not None and st.session_state.get("manual_text") is not None:
            left, right = st.columns(2)
            with left:
                _preview(uploaded_file)
            with right:
                st.text_area(
                    "Extracted text (fix any mistakes)",
                    key="manual_text",
                    height=320,
                )

            st.markdown("**Manual checklist**")
            ticks = [st.checkbox(item, key=f"manual_check_{i}") for i, item in enumerate(CHECKLIST)]
            st.text_area("Notes (optional)", key="manual_notes", height=80)

            done = sum(ticks)
            st.progress(done / len(CHECKLIST), text=f"{done} of {len(CHECKLIST)} items checked")
            if done == len(CHECKLIST):
                st.success("Manual review complete. Now confirm on the official site below.")
            else:
                st.info("Tick each item after comparing it with the original document.")

            st.markdown("**Confirm with the official source**")
            for doc, (issuer, url) in OFFICIAL_LINKS.items():
                st.markdown(f"- {doc}: [{issuer}]({url})")
            st.caption(
                "This tool does not decide whether a document is genuine. "
                "Only the issuing authority can do that."
            )
