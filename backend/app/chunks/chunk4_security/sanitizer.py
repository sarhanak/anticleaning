import re

def sanitize_filename(filename: str) -> str:
    """
    Sanitizes the filename to prevent directory traversal and other attacks.
    """
    # Remove path separators
    filename = re.sub(r'[/\\]', '', filename)
    # Keep only alphanumeric, dots, dashes, underscores
    filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
    return filename

def validate_file_size(size: int, max_size_mb: int = 10):
    """
    Validates that the file size is within limits.
    """
    if size > max_size_mb * 1024 * 1024:
        raise ValueError(f"File size exceeds {max_size_mb}MB limit")
