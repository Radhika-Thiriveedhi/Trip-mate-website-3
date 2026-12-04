import uuid
from datetime import datetime


def format_currency(amount):
    """Formats float/int into Indian Rupee format, e.g. ₹18,000"""
    try:
        val = float(amount)
        # Format with Indian grouping if desired or standard comma
        formatted = f"{val:,.0f}" if val.is_integer() else f"{val:,.2f}"
        return f"₹{formatted}"
    except (ValueError, TypeError):
        return "₹0"


def format_date(d, fmt='%d %b %Y'):
    """Format date or datetime gracefully"""
    if not d:
        return ""
    if isinstance(d, str):
        try:
            d = datetime.strptime(d, '%Y-%m-%d')
        except ValueError:
            return d
    return d.strftime(fmt)


def generate_reference(prefix='TRP'):
    """Generates unique human-readable tracking reference"""
    token = uuid.uuid4().hex[:8].upper()
    return f"{prefix}-{token}"


def truncate_text(text, max_len=120):
    """Truncates long descriptions with ellipsis cleanly."""
    if not text:
        return ""
    text = str(text).strip()
    return text if len(text) <= max_len else text[:max_len - 3].rstrip() + "..."


def safe_int(value, default=None):
    """Safely converts query or form values to integer without raising."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Safely convert a form or query input to float without raising."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default
