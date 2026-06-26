"""Input validation helpers for Indian-specific formats."""

import re

from email_validator import EmailNotValidError, validate_email as _validate_email_lib


# ---------------------------------------------------------------------------
# Phone
# ---------------------------------------------------------------------------

_INDIAN_MOBILE_RE = re.compile(r"^[6-9]\d{9}$")


def validate_phone(phone: str) -> str:
    """Validate an Indian mobile number (10 digits, starts with 6–9).

    Args:
        phone: Raw phone string (may contain country code prefix or spaces).

    Returns:
        Cleaned 10-digit phone number.

    Raises:
        ValueError if the number is invalid.
    """
    cleaned = re.sub(r"[\s\-\(\)]", "", phone)
    # Strip optional +91 or 0 prefix
    if cleaned.startswith("+91"):
        cleaned = cleaned[3:]
    elif cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    elif cleaned.startswith("0") and len(cleaned) == 11:
        cleaned = cleaned[1:]

    if not _INDIAN_MOBILE_RE.match(cleaned):
        raise ValueError(
            f"'{phone}' is not a valid Indian mobile number. "
            "Must be 10 digits starting with 6, 7, 8, or 9."
        )
    return cleaned


# ---------------------------------------------------------------------------
# Email
# ---------------------------------------------------------------------------

def validate_email(email: str) -> str:
    """Validate and normalise an e-mail address using the email-validator library.

    Args:
        email: Raw e-mail string.

    Returns:
        Normalised e-mail address (lower-cased, unicode-safe).

    Raises:
        ValueError if the address is syntactically invalid.
    """
    try:
        info = _validate_email_lib(email, check_deliverability=False)
        return info.normalized
    except EmailNotValidError as exc:
        raise ValueError(str(exc)) from exc


# ---------------------------------------------------------------------------
# Aadhaar
# ---------------------------------------------------------------------------

_AADHAAR_RE = re.compile(r"^\d{12}$")


def validate_aadhaar(number: str) -> str:
    """Validate an Aadhaar card number (12 numeric digits).

    Args:
        number: Raw Aadhaar string.

    Returns:
        Cleaned 12-digit string.

    Raises:
        ValueError if invalid.
    """
    cleaned = number.replace(" ", "").replace("-", "")
    if not _AADHAAR_RE.match(cleaned):
        raise ValueError(
            f"'{number}' is not a valid Aadhaar number. Must be exactly 12 digits."
        )
    return cleaned


# ---------------------------------------------------------------------------
# PAN card
# ---------------------------------------------------------------------------

_PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")


def validate_pan(pan: str) -> str:
    """Validate an Indian PAN card number (AAAAA9999A format).

    Args:
        pan: Raw PAN string.

    Returns:
        Uppercased PAN.

    Raises:
        ValueError if invalid.
    """
    upper = pan.strip().upper()
    if not _PAN_RE.match(upper):
        raise ValueError(
            f"'{pan}' is not a valid PAN number. "
            "Format must be AAAAA9999A (5 letters, 4 digits, 1 letter)."
        )
    return upper


# ---------------------------------------------------------------------------
# Pincode
# ---------------------------------------------------------------------------

_PINCODE_RE = re.compile(r"^\d{6}$")


def validate_pincode(pincode: str) -> str:
    """Validate an Indian postal pincode (6 numeric digits).

    Args:
        pincode: Raw pincode string.

    Returns:
        Cleaned 6-digit string.

    Raises:
        ValueError if invalid.
    """
    cleaned = pincode.strip()
    if not _PINCODE_RE.match(cleaned):
        raise ValueError(
            f"'{pincode}' is not a valid pincode. Must be exactly 6 digits."
        )
    return cleaned
