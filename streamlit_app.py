
import streamlit as st
import pytesseract

from document_verifier import render_document_verification
from graph_workflow import run_workflow
from manual_verification import render_manual_verification
from ocr_utils import extract_text_from_upload
from privacy import redact_sensitive


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Scheme Assistant| Government Scheme Assistant",
    page_icon="🏛️",
    layout="wide"
)


# ---------------- CUSTOM DESIGN ----------------



# SchemeSaathi - Classic Glow Theme


st.markdown("""
<style>

/* ===== CYBERFUNK SCHEME SAATHI ===== */

.stApp {
    background:
        radial-gradient(circle at 15% 20%, #172b50 0%, transparent 35%),
        radial-gradient(circle at 85% 80%, #35143f 0%, transparent 35%),
        #080b16;
    color: #e8faff;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1, h2, h3 {
    color: #00f5ff !important;
    font-weight: 900 !important;
    text-shadow:
        0 0 5px #00f5ff,
        0 0 15px #00f5ff;
}

/* Subheadings */
.stSubheader {
    color: #ff2bd6 !important;
}

/* Category buttons */
.st-key-education_btn button,
.st-key-agriculture_btn button,
.st-key-business_btn button,
.st-key-welfare_btn button {
    background: #111a2e !important;
    border: 2px solid #00f5ff !important;
    border-radius: 12px !important;
    color: #00f5ff !important;
    font-weight: 800 !important;
    transition: all 0.2s ease-in-out;
    box-shadow: 0 0 8px #00f5ff44;
}

/* Force category button text color */
.st-key-education_btn button *,
.st-key-agriculture_btn button *,
.st-key-business_btn button *,
.st-key-welfare_btn button * {
    color: #00f5ff !important;
}

/* Hover glow */
.st-key-education_btn button:hover,
.st-key-agriculture_btn button:hover,
.st-key-business_btn button:hover,
.st-key-welfare_btn button:hover {
    background: #00f5ff !important;
    border-color: #ff2bd6 !important;
    box-shadow:
        0 0 12px #00f5ff,
        0 0 25px #ff2bd6;
    transform: translateY(-3px);
}

/* Hover text */
.st-key-education_btn button:hover *,
.st-key-agriculture_btn button:hover *,
.st-key-business_btn button:hover *,
.st-key-welfare_btn button:hover * {
    color: #080b16 !important;
}

/* Text area */
.stTextArea textarea {
    background: #10182b !important;
    color: #e8faff !important;
    border: 1px solid #00f5ff !important;
    border-radius: 12px !important;
    box-shadow: 0 0 10px #00f5ff22;
}

/* Search button */
.st-key-find_scheme_btn button {
    background: linear-gradient(90deg, #00f5ff, #ff2bd6) !important;
    border: none !important;
    border-radius: 12px !important;
    color: #080b16 !important;
    font-weight: 900 !important;
    box-shadow: 0 0 15px #00f5ff66;
}

/* Search button text */
.st-key-find_scheme_btn button * {
    color: #080b16 !important;
    font-weight: 900 !important;
}

/* Input labels */
label, .stMarkdown p {
    color: #c8d9ff;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0d1222;
    border-right: 1px solid #00f5ff55;
}

/* Cards and expanders */
div[data-testid="stExpander"] {
    background: #10182b;
    border: 1px solid #ff2bd655;
    border-radius: 12px;
}

/* Divider */
hr {
    border-color: #00f5ff55 !important;
}

/* Hide Streamlit footer */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)




# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## 🏛️  SCHEME ASSISTANT")

    st.caption(
        "Government Scheme Discovery and Guidance"
    )

    st.divider()

    st.markdown("### How it works")

    st.markdown("""
    1. Describe your situation
    2. Find relevant schemes
    3. Review eligibility
    4. Get application guidance
    """)

    st.divider()

    st.info(
        "This application provides preliminary guidance. "
        "Always verify scheme requirements through official sources."
    )


# ---------------- HEADER ----------------


# ---------------- HEADER ----------------

st.markdown("""
<div style="text-align: center;">
    <h1 style="color: #00F5FF; margin-bottom: 8px;">
        ✦ SCHEME ASSISTANT
    </h1>
    <p style="color: #C8D9FF; font-size: 16px;">
        Your trusted guide to government welfare schemes
    </p>
</div>
""", unsafe_allow_html=True)


with st.container(border=True):
    st.markdown("### Welcome to ✦ SCHEME ASSISTANT")
    st.write(
        "Discover government schemes, check eligibility, "
        "and understand the application process."
    )

st.markdown("""
Discover government schemes based on your profile,
needs, and reviewed document information.
""")

st.markdown("""
</div>
""", unsafe_allow_html=True)



# ---------------- OCR DOCUMENT ASSISTANT ----------------

with st.expander(
    "📄 Document Assistant — Extract text using OCR",
    expanded=False
):

    st.write(
        "Upload a certificate or document. "
        "Extracted text can be reviewed before using it "
        "in your scheme search."
    )

    uploaded_file = st.file_uploader(
        "Upload PDF or image",
        type=["pdf", "png", "jpg", "jpeg"],
        key="document_upload"
    )

    if uploaded_file is not None:

        if st.button(
            "Extract text from document",
            key="extract_document"
        ):

            try:

                extracted_text = extract_text_from_upload(
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

                st.session_state["ocr_review_text"] = (
                    extracted_text
                )

                st.session_state["ocr_filename"] = (
                    uploaded_file.name
                )

                st.session_state["use_ocr_text"] = False

                if extracted_text:

                    st.success(
                        "Text extracted successfully. "
                        "Please review it below."
                    )

                else:

                    st.warning(
                        "No readable text was found. "
                        "Try a clearer document."
                    )

            except pytesseract.TesseractNotFoundError:

                st.error(
                    "Tesseract OCR is not installed or configured. "
                    "Check your Tesseract installation path."
                )

            except Exception as error:

                st.error(
                    f"OCR failed: {error}"
                )


    # Display extracted text

    if st.session_state.get("ocr_review_text"):

        st.caption(
            "File: "
            + st.session_state.get(
                "ocr_filename",
                "Uploaded document"
            )
        )

        st.text_area(
            "Review or edit extracted text",
            key="ocr_review_text",
            height=200
        )

        st.checkbox(
            "Use this reviewed text in my scheme search",
            key="use_ocr_text"
        )

        st.caption(
            "Review the extracted information carefully. "
            "Remove unnecessary personal details before searching."
        )

# ---------------- DOCUMENT VERIFICATION ----------------

render_document_verification(
    extract_text_from_upload
)
render_manual_verification(
    extract_text_from_upload
)


# ---------------- QUICK SEARCH CATEGORIES ----------------
# ---------------- QUICK SEARCH CATEGORIES ----------------

st.subheader("What kind of support do you need?")

if "query_input" not in st.session_state:
    st.session_state["query_input"] = ""

col1, col2, col3, col4 = st.columns(4)

if col1.button("🎓 Education", key="education_btn", use_container_width=True):
    st.session_state["query_input"] = (
        "I am a student looking for scholarships "
        "and education support."
    )

if col2.button("🌾 Agriculture", key="agriculture_btn", use_container_width=True):
    st.session_state["query_input"] = (
        "I am a farmer looking for agriculture, "
        "equipment, and irrigation support."
    )

if col3.button("💼 Business", key="business_btn", use_container_width=True):
    st.session_state["query_input"] = (
        "I want to start or grow a small business "
        "and need financial support."
    )

if col4.button("🏠 Welfare", key="welfare_btn", use_container_width=True):
    st.session_state["query_input"] = (
        "I want to find government welfare schemes "
        "for my family."
    )

# ---------------- USER SEARCH ----------------

st.subheader("Describe your situation")

user_query = st.text_area(
    "Enter your details",
    key="query_input",
    placeholder=(
        "Example: I am a 22-year-old student from "
        "Karnataka looking for scholarships. "
        "My family income is around ₹2 lakh per year..."
    ),
    height=130
)


# ---------------- SEARCH BUTTON ----------------
if st.button(
    "🔎 FIND GOVERNMENT SCHEMES",
    key="find_scheme_btn",
    use_container_width=True
):
    # Keep your existing search logic here

    if not user_query.strip():

        st.warning(
            "Please enter your situation first."
        )

    else:

        # Start with the user's typed query

        final_query = user_query.strip()


        # Add reviewed OCR text only with user consent

        if (
            st.session_state.get("use_ocr_text")
            and st.session_state.get("ocr_review_text")
        ):

            reviewed_text = (
                st.session_state["ocr_review_text"].strip()
            )

            # Limit the amount of document text sent
            reviewed_text = redact_sensitive(reviewed_text)[:5000]

            if reviewed_text:

                final_query += (
                    "\n\nInformation extracted from my "
                    "reviewed document:\n"
                    + reviewed_text
                )


        # ---------------- RUN EXISTING WORKFLOW ----------------

        try:

            with st.spinner(
                "Understanding your profile and "
                "finding relevant schemes..."
            ):

                result = run_workflow(final_query)


            # ---------------- USER PROFILE ----------------

            user_profile = result.get(
                "user_profile",
                {}
            )

            if user_profile:

                with st.expander(
                    "👤 Extracted Profile",
                    expanded=False
                ):

                    st.json(user_profile)


            # ---------------- RECOMMENDATIONS ----------------

            recommendations = result.get(
                "recommendations",
                []
            )


            if not recommendations:

                st.warning(
                    "No relevant schemes found. "
                    "Try adding your state, occupation, "
                    "income, or specific need."
                )


            else:

                st.subheader(
                    "Recommended Government Schemes"
                )

                st.caption(
                    f"Found {len(recommendations)} recommendation(s)"
                )


                # ---------------- SCHEME CARDS ----------------

                for index, item in enumerate(
                    recommendations,
                    start=1
                ):

                    scheme = item.get(
                        "scheme",
                        {}
                    )

                    eligibility = item.get(
                        "eligibility",
                        {}
                    )

                    application = item.get(
                        "application",
                        {}
                    )


                    scheme_name = scheme.get(
                        "scheme_name",
                        "Government Scheme"
                    )


                    with st.container(border=True):

                        st.markdown(
                            f"### {index}. {scheme_name}"
                        )


                        # Description

                        st.write(
                            scheme.get(
                                "description",
                                scheme.get(
                                    "benefits",
                                    "Review the official scheme details."
                                )
                            )
                        )


                        # Relevance score

                        st.metric(
                            "Relevance Score",
                            f"{item.get('score', 0.0):.3f}"
                        )


                        # Eligibility status

                        st.markdown(
                            f"**Eligibility status:** "
                            f"{eligibility.get('status', 'Not assessed')}"
                        )


                        # Tabs

                        tab1, tab2, tab3 = st.tabs(
                            [
                                "Eligibility",
                                "Application Guide",
                                "Scheme Details"
                            ]
                        )


                        # ---------------- ELIGIBILITY TAB ----------------

                        with tab1:

                            reasons = eligibility.get(
                                "reasons",
                                []
                            )

                            if reasons:

                                st.markdown(
                                    "**Reasons**"
                                )

                                for reason in reasons:

                                    st.write(
                                        f"• {reason}"
                                    )


                            information_needed = eligibility.get(
                                "information_needed",
                                []
                            )

                            if information_needed:

                                st.markdown(
                                    "**Information to verify**"
                                )

                                for detail in information_needed:

                                    st.write(
                                        f"• {detail}"
                                    )


                            st.caption(
                                "Eligibility is preliminary. "
                                "It is not official approval "
                                "or a guarantee."
                            )


                        # ---------------- APPLICATION TAB ----------------

                        with tab2:

                            st.markdown(
                                "**Documents required**"
                            )

                            documents = application.get(
                                "documents",
                                scheme.get(
                                    "documents_required",
                                    "Check the official scheme guidelines."
                                )
                            )

                            st.write(documents)


                            st.markdown(
                                "**How to apply**"
                            )

                            steps = application.get(
                                "steps",
                                scheme.get(
                                    "application_process",
                                    "Check the official scheme guidelines."
                                )
                            )

                            st.write(steps)


                        # ---------------- DETAILS TAB ----------------

                        with tab3:

                            st.write(
                                "**Scheme ID:**",
                                scheme.get(
                                    "scheme_id",
                                    "Not provided"
                                )
                            )

                            st.write(
                                "**Category:**",
                                scheme.get(
                                    "category",
                                    "Not provided"
                                )
                            )

                            st.write(
                                "**Beneficiaries:**",
                                scheme.get(
                                    "target_beneficiaries",
                                    "Not provided"
                                )
                            )

                            st.write(
                                "**State:**",
                                scheme.get(
                                    "state",
                                    "Central / not specified"
                                )
                            )


                        # ---------------- OFFICIAL LINKS ----------------

                        application_url = scheme.get(
                            "application_url",
                            ""
                        )

                        source_url = scheme.get(
                            "source_url",
                            ""
                        )


                        # Fallback to application agent URL

                        if not application_url:

                            application_url = application.get(
                                "official_website",
                                ""
                            )


                        st.markdown(
                            "**Official Links**"
                        )

                        link_col1, link_col2 = st.columns(2)


                        valid_application_url = (
                            isinstance(application_url, str)
                            and application_url.startswith(
                                ("https://", "http://")
                            )
                        )

                        valid_source_url = (
                            isinstance(source_url, str)
                            and source_url.startswith(
                                ("https://", "http://")
                            )
                        )


                        if valid_application_url:

                            link_col1.link_button(
                                "Apply / View Scheme",
                                application_url,
                                use_container_width=True
                            )

                        else:

                            link_col1.caption(
                                "Application link unavailable"
                            )


                        if valid_source_url:

                            link_col2.link_button(
                                "View Official Source",
                                source_url,
                                use_container_width=True
                            )

                        else:

                            link_col2.caption(
                                "Official source unavailable"
                            )


                        if (
                            not valid_application_url
                            and not valid_source_url
                        ):

                            st.warning(
                                "No official links are available "
                                "for this scheme."
                            )


            # ---------------- DISCLAIMER ----------------

            st.divider()

            st.caption(
                "Relevance scores measure text similarity, "
                "not eligibility probability. Eligibility "
                "assessments are preliminary. Verify all "
                "requirements through official sources."
            )


        except Exception as error:

            st.error(
                f"Something went wrong: {error}"
            )

            st.caption(
                "Check your Gemini API key, database connection, "
                "Docker container, and terminal traceback."
            )
