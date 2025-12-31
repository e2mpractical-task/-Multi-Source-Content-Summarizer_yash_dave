import os
import validators
from urllib.parse import urlparse, parse_qs
from pathlib import Path


def detect_input_type(user_input: str) -> str:
    """
    Detect the type of input (DOCX file, YouTube URL, or Loom URL).
    
    Args:
        user_input: User-provided input string
        
    Returns:
        str: One of "docx", "youtube", "loom", or "invalid"
    """
    # Edge case: Empty or whitespace-only input
    if not user_input or not user_input.strip():
        return "invalid"
    
    user_input = user_input.strip()

    # DOCX detection with edge case handling
    if user_input.lower().endswith(".docx"):
        # Handle both absolute and relative paths
        file_path = Path(user_input)
        
        # Check if file exists
        if not file_path.exists():
            return "invalid"
        
        # Edge case: Check if it's actually a file (not a directory)
        if not file_path.is_file():
            return "invalid"
        
        # Edge case: Check file permissions (readable)
        if not os.access(user_input, os.R_OK):
            return "invalid"
        
        # Edge case: Check file size (not empty, not too large)
        try:
            file_size = file_path.stat().st_size
            if file_size == 0:
                return "invalid"
            # Warn about very large files (>100MB) but still allow
            if file_size > 100 * 1024 * 1024:  # 100MB
                # Still return docx, but main.py can handle the warning
                pass
        except (OSError, ValueError) as e:
            return "invalid"
        
        return "docx"

    # URL detection with edge case handling
    try:
        # Edge case: Handle malformed URLs gracefully
        if not validators.url(user_input):
            return "invalid"
        
        parsed_url = urlparse(user_input)
        domain = parsed_url.netloc.lower()
        
        # Edge case: Empty domain
        if not domain:
            return "invalid"

        # YouTube detection with edge cases
        if "youtube.com" in domain or "youtu.be" in domain:
            # Edge case: Check if URL has proper structure
            if "youtu.be" in domain:
                # Short URL format: youtu.be/VIDEO_ID
                path = parsed_url.path.strip("/")
                if not path:
                    return "invalid"
            elif "youtube.com" in domain:
                # Standard URL format: youtube.com/watch?v=VIDEO_ID
                # Could also be /embed/VIDEO_ID or other formats
                if "/watch" in parsed_url.path:
                    # Check if 'v' parameter exists
                    params = parse_qs(parsed_url.query)
                    if "v" not in params or not params["v"]:
                        return "invalid"
            return "youtube"

        # Loom detection
        if "loom.com" in domain:
            # Edge case: Check if URL has proper structure
            path = parsed_url.path.strip("/")
            if not path:
                return "invalid"
            return "loom"
            
    except Exception:
        # Edge case: Any exception during URL parsing
        return "invalid"

    return "invalid"
