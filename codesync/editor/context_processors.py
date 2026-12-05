from .models import file_lifetime_label


def file_expiry(request):
    """Makes {{ file_expiry_label }} (e.g. "30 minutes") available in every template."""
    return {"file_expiry_label": file_lifetime_label()}