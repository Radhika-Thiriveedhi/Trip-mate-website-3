from datetime import date, datetime


def validate_dates(start_date, end_date):
    """
    Ensure start_date is not in the past and end_date is >= start_date.
    Returns (is_valid, error_message).
    """
    if isinstance(start_date, str):
        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        except ValueError:
            return False, "Invalid start date format. Expected YYYY-MM-DD."
            
    if isinstance(end_date, str):
        try:
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            return False, "Invalid end date format. Expected YYYY-MM-DD."

    today = date.today()
    if start_date < today:
        return False, "Start date cannot be in the past."

    if end_date < start_date:
        return False, "End date cannot be earlier than start date."

    return True, None


def validate_travelers_count(count, available_capacity):
    """Validate number of travelers against package or transport capacity."""
    try:
        count = int(count)
    except (ValueError, TypeError):
        return False, "Invalid number of travelers."

    if count <= 0:
        return False, "Must book for at least 1 traveler."

    if count > available_capacity:
        return False, f"Only {available_capacity} spots remain available."

    return True, None


def validate_positive_number(value, label="Value"):
    """Validate that a numeric input is strictly greater than zero; returns (ok, err)."""
    try:
        num = float(value)
    except (ValueError, TypeError):
        return False, f"{label} must be a valid number."
    if num <= 0:
        return False, f"{label} must be greater than zero."
    return True, None


def validate_future_date(target_date, label="Date"):
    """Ensure a single date string (YYYY-MM-DD) or date object is not in the past."""
    if isinstance(target_date, str):
        try:
            target_date = datetime.strptime(target_date, '%Y-%m-%d').date()
        except ValueError:
            return False, f"Invalid {label.lower()} format."
    if target_date < date.today():
        return False, f"{label} cannot be in the past."
    return True, None
