"""
utils/validators.py
--------------------
Small, reusable input-validation helpers shared by every form/route in
the app (student registration, company registration, job posting, etc).

Why centralise validation?
Validation logic must run on the SERVER even though we also validate in
JavaScript (for instant user feedback) — because client-side JS can
always be bypassed by a user editing requests directly. Putting the
canonical checks here means every route validates consistently.
"""

import re

EMAIL_REGEX = re.compile(r"^[\w\.\+\-]+\@[\w\-]+\.[a-zA-Z]{2,}$")
PHONE_REGEX = re.compile(r"^[6-9]\d{9}$")  # simple 10-digit Indian mobile pattern


def is_valid_email(email):
    """Returns True if `email` looks like a syntactically valid email."""
    return bool(email) and bool(EMAIL_REGEX.match(email.strip()))


def is_valid_phone(phone):
    """Returns True if `phone` is empty (optional field) or a valid 10-digit number."""
    if not phone:
        return True
    return bool(PHONE_REGEX.match(phone.strip()))


def is_strong_password(password):
    """
    Minimum password policy: at least 6 characters.
    (Kept intentionally simple for a student project — a production app
    would also require mixed case/numbers/symbols.)
    """
    return bool(password) and len(password) >= 6


def is_valid_cgpa(cgpa):
    """Returns True if cgpa is a number between 0 and 10."""
    try:
        value = float(cgpa)
        return 0 <= value <= 10
    except (TypeError, ValueError):
        return False


def required_fields_present(data, fields):
    """
    Checks that every field name in `fields` exists in `data` (a dict)
    and is not just whitespace.

    Returns:
        (True, None) if all present,
        (False, "fieldname") for the first missing field found.
    """
    for field in fields:
        value = data.get(field)
        if value is None or str(value).strip() == "":
            return False, field
    return True, None
