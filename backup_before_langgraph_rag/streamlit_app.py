
import streamlit as st
from llm import extract_user_profile
from orchestrator import run_assistant
from discovery_agent import discovery_agent
from eligibility import check_eligibility
from application_agent import application_agent

st.set_page_config(
    page_title="Government Scheme Assistant",
    page_icon="🏛️",
    layout="wide"
)

st.title("🏛️ Government Scheme Assistant")
st.write(
    "Discover government schemes based on your needs "
    "and get application guidance."
)

st.info(
    "Enter your situation in natural language. "
    "For example: I am a farmer from Karnataka with "
    "an annual income of 2 lakh."
)

user_query = st.text_area(
    "Describe your situation",
    placeholder="Tell us about your age, occupation, income, state, and the schemes you need...",
    height=120
)

if st.button("Find Government Schemes", type="primary"):
    if not user_query.strip():
        st.warning("Please enter your situation first.")
    else:
        try:
            with st.spinner("Understanding your profile with Gemini..."):
                user_profile = extract_user_profile(user_query)

            st.subheader("Extracted Profile")
            st.json(user_profile)

            with st.spinner("Searching for relevant schemes..."):
                results = discovery_agent(user_query, top_k=3)
                

            if not results:
                st.warning("No relevant schemes found.")
            else:
                st.subheader("Recommended Schemes")

                for result in results:
                    scheme = result["scheme"]
                    eligibility = check_eligibility(
                        scheme,
                        user_profile
                    )
                    application = application_agent(scheme)

                    with st.expander(
                        scheme.get("scheme_name", "Government Scheme"),
                        expanded=True
                    ):
                        st.write(
                            "**Relevance score:** "
                            f"{result['score']:.3f}"
                        )

                        st.write(
                            "**Eligibility status:** "
                            f"{eligibility['status']}"
                        )

                        if eligibility["reasons"]:
                            st.write("**Reasons**")
                            for reason in eligibility["reasons"]:
                                st.write(f"- {reason}")

                        if eligibility["information_needed"]:
                            st.write("**Information to verify**")
                            for item in eligibility["information_needed"]:
                                st.write(f"- {item}")

                        st.write("**Documents required**")
                        st.write(application["documents"])

                        st.write("**How to apply**")
                        st.write(application["steps"])

                        url = application["official_website"]

                        if url.startswith(("https://", "http://")):
                            st.link_button("View Official Scheme Details", url)
                        else:
                            st.write(url)

            st.caption(
                "Relevance scores measure text similarity, not eligibility "
                "probability. Verify requirements through official sources."
            )

        except Exception as error:
            st.error(f"Something went wrong: {error}")
            st.caption(
                "Check your Gemini API key, internet connection, "
                "dataset, and installed dependencies."
            )
