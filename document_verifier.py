
import re
import streamlit as st


DOCUMENT_TYPES = [
    "Auto-detect",
    "Aadhaar",
    "PAN Card",
    "Income Certificate",
    "Caste Certificate",
    "Domicile Certificate",
    "Student Marksheet",
    "Bank Passbook",
    "Ration Card",
    "Passport",
    "Driving Licence",
    "Other Document",
]


def detect_document_type(text):
    text = text.lower()

    keywords = {
        "Aadhaar": ["aadhaar", "uidai"],
        "PAN Card": ["permanent account number", "pan card"],
        "Income Certificate": ["income certificate"],
        "Caste Certificate": ["caste certificate", "community certificate"],
        "Domicile Certificate": ["domicile certificate", "residence certificate"],
        "Student Marksheet": ["marksheet", "statement of marks", "grade sheet"],
        "Bank Passbook": ["passbook", "ifsc", "bank branch"],
        "Ration Card": ["ration card", "public distribution system"],
        "Passport": ["passport", "passport authority"],
        "Driving Licence": ["driving licence", "driving license"],
    }

    for document, words in keywords.items():
        for word in words:
            if word in text:
                return document

    return "Other Document"


def mask_number(value):
    value = re.sub(r"\s+", "", value)

    if len(value) <= 4:
        return "*" * len(value)

    return "*" * (len(value) - 4) + value[-4:]


def verify_document(text, document_type):
    checks = []
    fields = {}

    def add_check(name, status, message):
        checks.append({
            "name": name,
            "status": status,
            "message": message
        })

    # Basic OCR check
    if len(text.strip()) >= 30:
        add_check(
            "OCR readability",
            "PASS",
            "Text was extracted from the document."
        )
    else:
        add_check(
            "OCR readability",
            "WARNING",
            "Very little text was extracted. Try a clearer scan."
        )

    # Aadhaar checks
    if document_type == "Aadhaar":
        match = re.search(
            r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)",
            text
        )

        if match:
            fields["Aadhaar number"] = mask_number(match.group())
            add_check(
                "Aadhaar number format",
                "PASS",
                "A 12-digit pattern was found. This is only a format check."
            )
        else:
            add_check(
                "Aadhaar number format",
                "WARNING",
                "Aadhaar number pattern was not detected."
            )

        add_check(
            "UIDAI Secure QR verification",
            "NOT CHECKED",
            "Cryptographic Secure QR verification is not implemented yet."
        )

    # PAN checks
    elif document_type == "PAN Card":
        match = re.search(
            r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
            text,
            re.I
        )

        if match:
            fields["PAN"] = mask_number(match.group())
            add_check(
                "PAN format",
                "PASS",
                "PAN-shaped text was found. Allotment is not verified."
            )
        else:
            add_check(
                "PAN format",
                "WARNING",
                "PAN format was not detected."
            )

    # Bank passbook checks
    elif document_type == "Bank Passbook":
        match = re.search(
            r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
            text,
            re.I
        )

        if match:
            fields["IFSC"] = match.group().upper()
            add_check(
                "IFSC format",
                "PASS",
                "IFSC-shaped code was found."
            )
        else:
            add_check(
                "IFSC format",
                "WARNING",
                "IFSC code was not detected."
            )

    # Certificate checks
    elif "Certificate" in document_type:
        match = re.search(
            r"(?:certificate|registration)\s*(?:no|number|id)"
            r"\s*[:#-]?\s*([A-Z0-9/-]{4,30})",
            text,
            re.I
        )

        if match:
            fields["Certificate number"] = mask_number(match.group(1))
            add_check(
                "Certificate number",
                "PASS",
                "A certificate number label was found."
            )
        else:
            add_check(
                "Certificate number",
                "WARNING",
                "Certificate number was not detected."
            )

    # Marksheet checks
    elif document_type == "Student Marksheet":
        if re.search(
            r"\b(marks|percentage|cgpa|grade|result|passed)\b",
            text,
            re.I
        ):
            add_check(
                "Marks or result",
                "PASS",
                "Marks or result-related text was found."
            )
        else:
            add_check(
                "Marks or result",
                "WARNING",
                "Marks or result fields were not detected."
            )

    # Generic checks for other document types
    else:
        add_check(
            "Document type",
            "INFO",
            "Basic OCR and format checks were performed."
        )

    # Important limitation
    add_check(
        "Official issuer verification",
        "NOT CHECKED",
        "No government database or issuer portal was queried."
    )

    add_check(
        "Digital signature verification",
        "NOT CHECKED",
        "No cryptographic signature was validated."
    )

    return {
        "document_type": document_type,
        "checks": checks,
        "fields": fields
    }


def render_document_verification(extract_text_function):

    with st.expander(
        "🧾 Document Verification Assistant",
        expanded=False
    ):

        st.write(
            "Upload a document to extract text and perform "
            "basic document-specific checks."
        )

        uploaded_file = st.file_uploader(
            "Upload PDF or image",
            type=["pdf", "png", "jpg", "jpeg"],
            key="verification_document_upload"
        )

        selected_type = st.selectbox(
            "Select document type",
            DOCUMENT_TYPES,
            key="verification_document_type"
        )

        if uploaded_file is not None:

            if st.button(
                "Verify Document",
                key="verify_document_button",
                use_container_width=True
            ):

                try:
                    text = extract_text_function(
                        uploaded_file.name,
                        uploaded_file.getvalue()
                    )

                    if selected_type == "Auto-detect":
                        selected_type = detect_document_type(text)

                    report = verify_document(
                        text,
                        selected_type
                    )

                    st.session_state["verification_report"] = report

                except Exception as error:
                    st.error(
                        f"Document processing failed: {error}"
                    )

        report = st.session_state.get(
            "verification_report"
        )

        if report:

            st.markdown("### Verification Report")

            st.info(
                f"Document type: {report['document_type']}"
            )

            st.warning(
                "These checks do not prove that the document "
                "is genuine or officially issued."
            )

            if report["fields"]:
                st.markdown("### Detected Fields")
                st.json(report["fields"])

            st.markdown("### Checks")

            for check in report["checks"]:

                message = (
                    f"**{check['status']}** — "
                    f"{check['name']}: {check['message']}"
                )

                if check["status"] == "PASS":
                    st.success(message)

                elif check["status"] == "WARNING":
                    st.warning(message)

                else:
                    st.write(message)
