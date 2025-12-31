from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled, VideoUnavailable
import os
from pathlib import Path


# ---------- DOCX ----------
def extract_docx_text(file_path: str) -> str:
    """
    Extract text from a DOCX file with comprehensive error handling.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        str: Extracted text content
        
    Raises:
        ValueError: For various error conditions with descriptive messages
    """
    # Edge case: Empty or None file path
    if not file_path or not file_path.strip():
        raise ValueError("File path is empty or invalid.")
    
    file_path = file_path.strip()
    
    # Edge case: File doesn't exist
    if not os.path.exists(file_path):
        raise ValueError(f"File not found: '{file_path}'. Please check the path and try again.")
    
    # Edge case: Path is a directory, not a file
    if os.path.isdir(file_path):
        raise ValueError(f"'{file_path}' is a directory, not a file. Please provide a DOCX file path.")
    
    # Edge case: File is not readable
    if not os.access(file_path, os.R_OK):
        raise ValueError(f"File '{file_path}' is not readable. Please check file permissions.")
    
    # Edge case: File is empty
    if os.path.getsize(file_path) == 0:
        raise ValueError(f"File '{file_path}' is empty.")
    
    # Edge case: File extension check (additional validation)
    if not file_path.lower().endswith('.docx'):
        raise ValueError(f"File '{file_path}' does not have a .docx extension.")
    
    try:
        # Edge case: File is corrupted or not a valid DOCX
        try:
            doc = Document(file_path)
        except PackageNotFoundError:
            raise ValueError(f"'{file_path}' is not a valid DOCX file or the file is corrupted.")
        except Exception as e:
            raise ValueError(f"Failed to open DOCX file '{file_path}': {str(e)}")
        
        # Edge case: Document has no paragraphs
        if not doc.paragraphs:
            raise ValueError(f"No content found in DOCX file '{file_path}'. The file may be empty or corrupted.")
        
        # Extract text from paragraphs
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        
        # Edge case: All paragraphs are empty (only whitespace)
        if not paragraphs:
            raise ValueError(
                f"No text content found in the DOCX file '{file_path}'. "
                "The file may contain only images, formatting, or empty paragraphs."
            )
        
        # Edge case: Very large content (warn but continue)
        full_text = "\n".join(paragraphs)
        if len(full_text) > 10_000_000:  # 10MB of text
            # Still return, but main.py can handle warnings
            pass
        
        return full_text
        
    except ValueError:
        # Re-raise ValueError as-is (already has good error messages)
        raise
    except PermissionError:
        raise ValueError(f"Permission denied when reading file '{file_path}'. Please check file permissions.")
    except MemoryError:
        raise ValueError(f"File '{file_path}' is too large to process. Please use a smaller file.")
    except Exception as e:
        raise ValueError(f"Unexpected error reading DOCX file '{file_path}': {str(e)}")


# ---------- YOUTUBE ----------
def extract_youtube_id(url: str) -> str | None:
    """
    Extract YouTube video ID from various URL formats.
    
    Args:
        url: YouTube URL in various formats
        
    Returns:
        str: Video ID if found, None otherwise
    """
    # Edge case: Empty URL
    if not url or not url.strip():
        return None
    
    try:
        parsed_url = urlparse(url.strip())

        # Edge case: Invalid URL structure
        if not parsed_url.netloc:
            return None

        # Short URL format: youtu.be/VIDEO_ID
        if "youtu.be" in parsed_url.netloc.lower():
            video_id = parsed_url.path.lstrip("/").split("?")[0].split("/")[0]
            # Edge case: Empty video ID
            if not video_id:
                return None
            return video_id

        # Standard URL format: youtube.com/watch?v=VIDEO_ID
        if "youtube.com" in parsed_url.netloc.lower():
            # Check watch URL
            if "/watch" in parsed_url.path:
                params = parse_qs(parsed_url.query)
                video_id = params.get("v", [None])[0]
                if video_id:
                    return video_id
            
            # Check embed URL: youtube.com/embed/VIDEO_ID
            if "/embed/" in parsed_url.path:
                video_id = parsed_url.path.split("/embed/")[-1].split("?")[0].split("/")[0]
                if video_id:
                    return video_id
            
            # Check short URL format: youtube.com/v/VIDEO_ID
            if "/v/" in parsed_url.path:
                video_id = parsed_url.path.split("/v/")[-1].split("?")[0].split("/")[0]
                if video_id:
                    return video_id

        return None
    except Exception:
        # Edge case: Any parsing error
        return None


def extract_youtube_transcript(url: str) -> str:
    """
    Extract transcript from a YouTube video URL with comprehensive error handling.
    
    Args:
        url: YouTube video URL
        
    Returns:
        str: Transcript text
        
    Raises:
        ValueError: For various error conditions with descriptive messages
    """
    # Edge case: Empty URL
    if not url or not url.strip():
        raise ValueError("YouTube URL is empty or invalid.")
    
    # Extract video ID
    video_id = extract_youtube_id(url)
    if not video_id:
        raise ValueError(
            f"Invalid YouTube URL: '{url}'. "
            "Please provide a valid YouTube URL (e.g., https://www.youtube.com/watch?v=VIDEO_ID or https://youtu.be/VIDEO_ID)."
        )
    
    # Edge case: Video ID format validation
    # YouTube video IDs are typically 11 characters, but some formats might differ
    # We'll still try to fetch regardless of length
    
    try:
        # Create API instance and fetch transcript
        ytt_api = YouTubeTranscriptApi()
        
        # Edge case: Network timeout or connection errors
        try:
            fetched = ytt_api.fetch(video_id)
        except Exception as fetch_error:
            # Check for specific error types
            if isinstance(fetch_error, NoTranscriptFound):
                raise ValueError(
                    f"No captions/transcript available for video ID '{video_id}'.\n"
                    "The video may not have captions enabled, transcripts may be disabled, "
                    "or the video may not support automatic captions."
                )
            elif isinstance(fetch_error, TranscriptsDisabled):
                raise ValueError(
                    f"Transcripts are disabled for video ID '{video_id}'.\n"
                    "The video owner has disabled transcript access."
                )
            elif isinstance(fetch_error, VideoUnavailable):
                raise ValueError(
                    f"Video '{video_id}' is unavailable.\n"
                    "The video may have been deleted, made private, or is not accessible."
                )
            else:
                # Re-raise to be caught by outer exception handler
                raise
        
        # Edge case: Empty transcript list
        if not fetched:
            raise ValueError(f"Transcript for video '{video_id}' is empty or unavailable.")
        
        # Join text from each snippet
        try:
            full_text = " ".join(snippet.text for snippet in fetched)
        except (AttributeError, TypeError) as e:
            raise ValueError(
                f"Error processing transcript data for video '{video_id}': {str(e)}. "
                "The transcript format may be unexpected."
            )
        
        # Edge case: Resulting text is empty or only whitespace
        if not full_text or not full_text.strip():
            raise ValueError(
                f"Transcript for video '{video_id}' is empty after processing. "
                "The video may have no spoken content or captions may be incomplete."
            )
        
        # Edge case: Very large transcript (warn but continue)
        if len(full_text) > 10_000_000:  # 10MB of text
            # Still return, but main.py can handle warnings
            pass
        
        return full_text
        
    except ValueError:
        # Re-raise ValueError as-is (already has good error messages)
        raise
    except ConnectionError:
        raise ValueError(
            f"Network error while fetching transcript for video '{video_id}'.\n"
            "Please check your internet connection and try again."
        )
    except TimeoutError:
        raise ValueError(
            f"Request timed out while fetching transcript for video '{video_id}'.\n"
            "The YouTube service may be slow or unavailable. Please try again later."
        )
    except Exception as e:
        error_msg = str(e)
        if "NoTranscriptFound" in error_msg or "transcript" in error_msg.lower():
            raise ValueError(
                f"No transcript available for video '{video_id}': {error_msg}\n"
                "Please ensure the video has captions enabled."
            )
        raise ValueError(
            f"Error fetching YouTube transcript for video '{video_id}': {error_msg}\n"
            "Please verify the video URL and ensure the video has captions enabled."
        )


# ---------- LOOM ----------
def extract_loom_transcript(url: str) -> str:
    """
    Placeholder for Loom transcript extraction.
    
    Args:
        url: Loom video URL
        
    Returns:
        str: Message indicating Loom is not supported
        
    Raises:
        ValueError: If URL is invalid
    """
    # Edge case: Empty URL
    if not url or not url.strip():
        raise ValueError("Loom URL is empty or invalid.")
    
    # Edge case: Validate URL format
    try:
        parsed_url = urlparse(url.strip())
        if not parsed_url.netloc or "loom.com" not in parsed_url.netloc.lower():
            raise ValueError(f"Invalid Loom URL: '{url}'. Please provide a valid Loom video URL.")
    except Exception as e:
        raise ValueError(f"Error parsing Loom URL: {str(e)}")
    
    # Return informative message
    return (
        "Loom transcript extraction is not supported automatically.\n"
        "Please download the transcript manually and provide it as a DOCX file, "
        "or use a different video platform (YouTube) that supports automatic transcript extraction."
    )
