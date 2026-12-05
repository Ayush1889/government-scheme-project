
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# 1. Load the CSV from the same folder as rag.py
CSV_PATH = Path(__file__).resolve().parent / "government_schemes.csv"

with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    schemes = list(reader)

if not schemes:
    raise ValueError("government_schemes.csv contains no scheme records.")

# Remove whitespace from CSV headers and values.
schemes = [
    {
        str(key).strip(): (
            value.strip() if isinstance(value, str) else value
        )
        for key, value in scheme.items()
        if key is not None
    }
    for scheme in schemes
]

# Check that essential columns exist.
required_columns = {
    "scheme_name",
    "description",
    "documents_required",
    "application_process",
    "application_url",
}

missing_columns = required_columns - set(schemes[0].keys())

if missing_columns:
    raise ValueError(
        f"Missing CSV columns: {', '.join(sorted(missing_columns))}"
    )

# 2. Build searchable text for every scheme.
documents = []

for scheme in schemes:
    searchable_text = " ".join(
        str(value)
        for value in scheme.values()
        if value
    )
    documents.append(searchable_text)

# Keep the TF-IDF approach used by your existing project.
vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    sublinear_tf=True
)

document_vectors = vectorizer.fit_transform(documents)


# 3. Keywords used to identify the user's intent.
EDUCATION_KEYWORDS = [
    "student",
    "scholarship",
    "scholarships",
    "education",
    "educational",
    "college",
    "colleges",
    "university",
    "universities",
    "school fees",
    "college fees",
    "tuition",
    "tuition fees",
    "financial assistance for education",
    "b.tech",
    "engineering student",
    "post matric",
    "post-matric",
    "merit scholarship",
    "student financial aid",
    "study",
    "admission",
]

HOUSING_KEYWORDS = [
    "housing",
    "house",
    "pucca house",
    "home construction",
    "awas yojana",
    "housing assistance",
]


def contains_keyword(text, keywords):
    """Check whether text contains any keyword."""
    text = text.lower()

    return any(
        keyword in text
        for keyword in keywords
    )


def is_education_scheme(scheme):
    """Check scheme-specific fields for education relevance."""
    fields = [
        "scheme_name",
        "description",
        "target_group",
        "eligibility",
        "benefits",
    ]

    scheme_text = " ".join(
        str(scheme.get(field, ""))
        for field in fields
    )

    return contains_keyword(
        scheme_text,
        EDUCATION_KEYWORDS
    )


def search_schemes(query, top_k=3):
    """
    Search for relevant schemes.

    Returns:
        [
            {
                "scheme": complete_csv_record,
                "score": similarity_score
            }
        ]
    """
    if not isinstance(query, str) or not query.strip():
        return []

    if top_k <= 0:
        return []

    query = query.strip()

    education_intent = contains_keyword(
        query,
        EDUCATION_KEYWORDS
    )

    housing_intent = contains_keyword(
        query,
        HOUSING_KEYWORDS
    )

    # 4. Filter candidates according to the user's main intent.
    candidate_indexes = []

    for index, scheme in enumerate(schemes):

        # Education queries should prioritize education schemes,
        # even if the user also mentions income or housing.
        if education_intent and not housing_intent:
            if not is_education_scheme(scheme):
                continue

        candidate_indexes.append(index)

    if not candidate_indexes:
        return []

    # 5. Calculate TF-IDF similarity.
    query_vector = vectorizer.transform([query])

    candidate_vectors = document_vectors[candidate_indexes]

    scores = cosine_similarity(
        query_vector,
        candidate_vectors
    )[0]

    # 6. Sort from highest to lowest similarity.
    ranked_results = sorted(
        zip(candidate_indexes, scores),
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for index, score in ranked_results:

        # Skip documents with no shared searchable terms.
        if score <= 0:
            continue

        scheme = schemes[index]

        # Don't return unnamed or empty CSV records.
        if not scheme.get("scheme_name"):
            continue

        results.append({
            "scheme": scheme,
            "score": float(score)
        })

        if len(results) >= top_k:
            break

    return results
