VALID_SELECTORS = {
    '.app', '.header', '.dashboard', '.card', '.footer', '.sidebar'
}

def validate_selector(selector: str) -> bool:
    """Returns True if the selector exists in the known layout structure."""
    return selector in VALID_SELECTORS
