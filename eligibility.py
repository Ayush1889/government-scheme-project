
import re


def normalize(value):
    """Convert a value to lowercase text safely."""
    if value is None:
        return ""

    return str(value).strip().lower()


def parse_income(value):
    """Convert a numeric income value into rupees."""
    if value is None or isinstance(value, bool):
        return None

    try:
        income = float(value)
        return income if income >= 0 else None
    except (TypeError, ValueError):
        return None


def find_age_range(text):
    """Find clearly stated age ranges such as 18-40 or 18 to 40."""
    patterns = [
        r"\b(\d{1,3})\s*[-–]\s*(\d{1,3})\s*(?:years?|yrs?)?\b",
        r"\b(\d{1,3})\s+to\s+(\d{1,3})\s*(?:years?|yrs?)?\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            minimum = int(match.group(1))
            maximum = int(match.group(2))

            if minimum <= maximum:
                return minimum, maximum

    return None


def find_income_limit(text):
    """
    Find a clearly stated annual income limit.
    Returns the limit in rupees, or None if it cannot be identified.
    """
    patterns = [
        r"(?:income|earnings|family income|parental income)"
        r".{0,100}?"
        r"(?:not exceed|does not exceed|below|less than|up to|"
        r"upto|maximum|max|limit of|within|should be at most)"
        r"\s*(?:rs\.?|inr|₹)?\s*"
        r"(\d+(?:,\d{3})*(?:\.\d+)?)\s*"
        r"(crore|crores|lakh|lakhs|lac|lacs)?",

        r"(?:not exceed|does not exceed|below|less than|up to|"
        r"upto|maximum|max|limit of|within|should be at most)"
        r"\s*(?:annual family income|family income|annual income|"
        r"income)\s*(?:of)?\s*(?:rs\.?|inr|₹)?\s*"
        r"(\d+(?:,\d{3})*(?:\.\d+)?)\s*"
        r"(crore|crores|lakh|lakhs|lac|lacs)?",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if not match:
            continue

        try:
            amount = float(match.group(1).replace(",", ""))
        except ValueError:
            continue

        unit = (match.group(2) or "").lower()

        if unit in ("lakh", "lakhs", "lac", "lacs"):
            amount *= 100000
        elif unit in ("crore", "crores"):
            amount *= 10000000

        return amount

    return None


def check_eligibility(scheme, user_profile):
    reasons = []
    information_needed = []
    has_mismatch = False
    has_assessable_criterion = False

    # Read user information
    age = user_profile.get("age")
    income = parse_income(user_profile.get("income"))
    state = normalize(user_profile.get("state"))
    occupation = normalize(user_profile.get("occupation"))
    gender = normalize(user_profile.get("gender"))
    category = normalize(user_profile.get("category"))

    # Read scheme information
    eligibility_text = normalize(scheme.get("eligibility"))
    target_group = normalize(scheme.get("target_group"))
    scheme_name = normalize(scheme.get("scheme_name"))

    # Use the eligibility text for specific rules.
    # Target-group information is used for broad matching only.
    combined_text = " ".join(
        [scheme_name, target_group, eligibility_text]
    )

    # --------------------------------
    # AGE CHECK
    # --------------------------------

    age_range = find_age_range(eligibility_text)

    if age_range:
        minimum_age, maximum_age = age_range

        if age is None:
            information_needed.append(
                f"Verify the applicant's age against the "
                f"{minimum_age}-{maximum_age} year requirement."
            )
        else:
            try:
                applicant_age = int(age)

                if minimum_age <= applicant_age <= maximum_age:
                    has_assessable_criterion = True
                    reasons.append(
                        f"Age matches the stated "
                        f"{minimum_age}-{maximum_age} year requirement."
                    )
                else:
                    has_assessable_criterion = True
                    has_mismatch = True
                    reasons.append(
                        f"Age does not match the stated "
                        f"{minimum_age}-{maximum_age} year requirement."
                    )
            except (TypeError, ValueError):
                information_needed.append(
                    "A valid applicant age is required."
                )
    elif re.search(r"\b(age|years old|year of age)\b", eligibility_text):
        information_needed.append(
            "The scheme mentions age, but its exact age requirement "
            "could not be identified automatically."
        )

    # --------------------------------
    # INCOME CHECK
    # --------------------------------

    income_limit = find_income_limit(eligibility_text)

    if income_limit is not None:
        if income is None:
            information_needed.append(
                "Annual family income is required to check the "
                "stated income limit."
            )
        else:
            has_assessable_criterion = True

            if income <= income_limit:
                reasons.append(
                    "Reported income is within the identified "
                    f"limit of Rs. {income_limit:,.0f}."
                )
            else:
                has_mismatch = True
                reasons.append(
                    "Reported income exceeds the identified "
                    f"limit of Rs. {income_limit:,.0f}."
                )
    elif re.search(
        r"\b(income|economically weaker|financially weaker)\b",
        eligibility_text
    ):
        information_needed.append(
            "Income-related eligibility is mentioned, but the "
            "exact income rule could not be identified automatically."
        )

    # --------------------------------
    # TARGET GROUP CHECK
    # --------------------------------

    # Recognize a few broad target groups only when the scheme
    # explicitly mentions them.
    student_scheme = any(
        term in combined_text
        for term in ["student", "scholarship", "college", "university"]
    )

    farmer_scheme = "farmer" in combined_text or "farmers" in combined_text

    women_scheme = (
        "women" in target_group or "women" in eligibility_text
    )

    sc_st_scheme = (
        "sc/st" in eligibility_text
        or "scheduled caste" in eligibility_text
        or "scheduled tribe" in eligibility_text
    )

    obc_scheme = (
        "obc" in target_group or "obc" in eligibility_text
    )

    # Student / farmer matching
    if student_scheme:
        if not occupation:
            information_needed.append(
                "Confirm whether the applicant is currently a student."
            )
        elif "student" in occupation:
            has_assessable_criterion = True
            reasons.append(
                "The applicant's occupation matches the student-related "
                "target group."
            )
        else:
            has_assessable_criterion = True
            has_mismatch = True
            reasons.append(
                "The scheme appears student-focused, but the provided "
                "occupation is not student."
            )

    elif farmer_scheme:
        if not occupation:
            information_needed.append(
                "Confirm whether the applicant is a farmer."
            )
        elif "farmer" in occupation or "agricultur" in occupation:
            has_assessable_criterion = True
            reasons.append(
                "The applicant's occupation matches the farmer-related "
                "target group."
            )
        else:
            has_assessable_criterion = True
            has_mismatch = True
            reasons.append(
                "The scheme targets farmers, but the provided "
                "occupation does not match."
            )

    # Gender requirement
    if women_scheme:
        if not gender:
            information_needed.append(
                "Gender-related eligibility must be verified."
            )
        elif gender in ["female", "woman", "women"]:
            has_assessable_criterion = True
            reasons.append(
                "The provided gender matches the stated women-related "
                "target group."
            )
        else:
            has_assessable_criterion = True
            has_mismatch = True
            reasons.append(
                "The provided gender does not match the stated "
                "women-related target group."
            )

    # Category requirement
    if sc_st_scheme:
        if not category:
            information_needed.append(
                "Verify whether the applicant belongs to the "
                "required SC/ST category."
            )
        elif category.upper() in ["SC", "ST"]:
            has_assessable_criterion = True
            reasons.append(
                "The provided category matches the stated SC/ST group."
            )
        else:
            has_assessable_criterion = True
            has_mismatch = True
            reasons.append(
                "The provided category does not match the stated "
                "SC/ST target group."
            )

    if obc_scheme:
        if not category:
            information_needed.append(
                "Verify OBC category and any applicable subcategory "
                "requirements."
            )
        elif category.upper() == "OBC":
            has_assessable_criterion = True
            reasons.append(
                "The provided category matches the stated OBC group. "
                "Any additional conditions still need verification."
            )
        else:
            has_assessable_criterion = True
            has_mismatch = True
            reasons.append(
                "The scheme mentions OBC applicants, but the provided "
                "category does not match."
            )

    # --------------------------------
    # STATE CHECK
    # --------------------------------

    if not state:
        information_needed.append(
            "State or domicile information is required for verification."
        )
    else:
        # A supplied state is not proof of satisfying domicile rules.
        reasons.append(
            f"State provided: {state.title()}. Check any scheme-specific "
            "state or domicile restrictions."
        )

        if re.search(r"\b(state|domicile|resident|residing)\b", eligibility_text):
            information_needed.append(
                "Verify the scheme's specific state, residence, "
                "or domicile conditions."
            )
    
    # --------------------------------
    # SCHEME-SPECIFIC VERIFICATION
    # --------------------------------

    if "swanath" in scheme_name:
        information_needed.append(
            "Verify the applicant's specific Swanath eligibility category, "
            "technical course, institution, and current official conditions."
        )

    elif "yasasvi" in scheme_name:
        information_needed.append(
            "Verify the required OBC, EBC, or DNT category, applicable "
            "family-income ceiling, eligible college, and current conditions."
        )

    elif "pm-usp" in scheme_name or "central sector scheme of scholarship" in scheme_name:
        information_needed.append(
            "Verify academic merit requirements, family-income limit, "
            "course, institution, and current official conditions."
        )
        

    # --------------------------------
    # OTHER IMPORTANT CONDITIONS
    # --------------------------------

    if "landholding" in combined_text or "land owner" in combined_text:
        information_needed.append(
            "Verify landholding records and any required farmer documents."
        )

    if any(term in combined_text for term in [
        "entrance exam", "entrance examination", "merit list",
        "marks obtained", "academic performance", "minimum marks",
        "admission to", "admitted to", "recognized institution"
    ]):
        information_needed.append(
            "Verify the relevant academic, admission, merit, or institution "
            "requirements."
        )

    if any(term in combined_text for term in [
        "first year", "first-year", "first generation",
        "orphan", "parent deceased", "wards of"
    ]):
        information_needed.append(
            "Verify any special applicant-status or study-year conditions."
        )

    if not eligibility_text:
        information_needed.append(
            "The dataset does not provide detailed eligibility criteria "
            "for this scheme."
        )

    # Remove duplicate messages while preserving order
    information_needed = list(dict.fromkeys(information_needed))
    reasons = list(dict.fromkeys(reasons))

    # --------------------------------
    # FINAL STATUS
    # --------------------------------

    if has_mismatch:
        status = "Not Eligible"
    elif information_needed:
        status = "Potentially Eligible"
    elif has_assessable_criterion:
        status = "Likely Matches Criteria"
    else:
        status = "Information Needed"
        information_needed.append(
            "The available scheme data is insufficient to assess "
            "eligibility reliably."
        )

    return {
        "status": status,
        "reasons": reasons,
        "information_needed": information_needed
    }
