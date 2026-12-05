
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set.")

client = genai.Client(api_key=api_key)



def extract_user_profile(user_query):
    prompt = f"""
You are a profile extraction system for a Government Scheme Assistant.

Extract only information explicitly provided by the user.

User query:
{user_query}

Return one JSON object using exactly these fields:
{{
    "name": null,
    "date_of_birth": null,
    "age": null,
    "income": null,
    "state": null,
    "occupation": null,
    "gender": null,
    "category": null
}}

Rules:
1. Do not guess missing information.
2. Use null for information that is not provided.
3. Name must be a string or null.
4. Date of birth must be in YYYY-MM-DD format or null.
5. Age must be a number or null.
6. Income must be a yearly amount in INR or null.
7. Convert expressions such as "2 lakh" to 200000.
8. State, occupation, gender, and category must be strings or null.
9. Do not include explanations outside the JSON object.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    text = response.text.strip()
    profile = json.loads(text)

    required_fields = [
        "name",
        "date_of_birth",
        "age",
        "income",
        "state",
        "occupation",
        "gender",
        "category"
    ]

    # Check that Gemini returned a JSON object
    if not isinstance(profile, dict):
        raise ValueError("Gemini did not return a JSON object.")

    # Ensure every expected field exists
    for field in required_fields:
        profile.setdefault(field, None)

    # Reject unexpected fields
    profile = {
        field: profile[field]
        for field in required_fields
    }

    return profile
