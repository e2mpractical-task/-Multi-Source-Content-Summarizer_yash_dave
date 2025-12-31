import os
from dotenv import load_dotenv
import google.genai as genai
import time

load_dotenv()
GEN_API_KEY = os.getenv("GEN_API_KEY")

# Edge case: API key not found
if not GEN_API_KEY:
    raise ValueError(
        "Gemini API key not found in .env file.\n"
        "Please create a .env file with GEN_API_KEY=your_api_key"
    )

# Edge case: API key is empty or whitespace
if not GEN_API_KEY.strip():
    raise ValueError("GEN_API_KEY in .env file is empty. Please provide a valid API key.")

# Create a client instance with the API key
try:
    client = genai.Client(api_key=GEN_API_KEY.strip())
except Exception as e:
    raise ValueError(f"Failed to initialize Gemini API client: {str(e)}. Please check your API key.")


# ---------- Chunking ----------
def chunk_text(text, max_length=1000):
    """
    Split text into chunks for processing with edge case handling.
    
    Args:
        text: Text to chunk
        max_length: Maximum length of each chunk in characters
        
    Returns:
        list: List of text chunks
    """
    # Edge case: Empty or None text
    if not text:
        return []
    
    # Edge case: Text is only whitespace
    if not text.strip():
        return []
    
    # Edge case: Invalid max_length
    if max_length <= 0:
        max_length = 1000  # Default fallback
    
    # Edge case: Text is shorter than max_length
    if len(text) <= max_length:
        return [text.strip()]
    
    words = text.split()
    
    # Edge case: No words (shouldn't happen after strip check, but safety)
    if not words:
        return []
    
    chunks = []
    current = []
    current_len = 0
    
    for word in words:
        word_len = len(word) + 1  # +1 for space
        current_len += word_len
        current.append(word)
        
        if current_len >= max_length:
            chunk_text = " ".join(current)
            if chunk_text.strip():  # Only add non-empty chunks
                chunks.append(chunk_text)
            current = []
            current_len = 0
    
    # Add remaining words
    if current:
        chunk_text = " ".join(current)
        if chunk_text.strip():  # Only add non-empty chunks
            chunks.append(chunk_text)
    
    # Edge case: All chunks were empty (shouldn't happen, but safety)
    if not chunks:
        return [text.strip()]
    
    return chunks


# ---------- Summarization ----------
def summarize_text(text):
    """
    Summarize text using Gemini API with comprehensive error handling.
    
    Args:
        text: Text to summarize
        
    Returns:
        str: Summarized text
        
    Raises:
        ValueError: For various error conditions with descriptive messages
    """
    # Edge case: Empty or None text
    if not text:
        raise ValueError("Cannot summarize empty text. Please provide content to summarize.")
    
    # Edge case: Text is only whitespace
    if not text.strip():
        raise ValueError("Cannot summarize text that contains only whitespace.")
    
    # Edge case: Very short text (might not need summarization)
    if len(text.strip()) < 50:
        # Return as-is for very short text
        return text.strip()
    
    # Chunk the text
    try:
        chunks = chunk_text(text)
    except Exception as e:
        raise ValueError(f"Error chunking text for summarization: {str(e)}")
    
    # Edge case: No chunks created
    if not chunks:
        raise ValueError("Failed to create text chunks for summarization.")
    
    summaries = []
    max_retries = 3
    retry_delay = 1  # seconds
    
    for i, chunk in enumerate(chunks):
        # Edge case: Empty chunk
        if not chunk or not chunk.strip():
            continue
        
        prompt = f"""Provide a brief, concise summary of the following text in 2-3 sentences. 
Focus only on the main points and key ideas. Be direct and avoid unnecessary details.

Text to summarize:
{chunk}"""
        
        # Retry logic for API calls
        last_error = None
        for attempt in range(max_retries):
            try:
                # Edge case: API rate limiting - add delay between requests
                if i > 0:  # Don't delay first request
                    time.sleep(0.5)  # Small delay to avoid rate limits
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                
                # Edge case: Empty or invalid response
                if not response or not hasattr(response, 'text'):
                    raise ValueError("Invalid response from API: missing text attribute")
                
                summary_text = response.text
                
                # Edge case: Response text is empty
                if not summary_text or not summary_text.strip():
                    # Skip empty summaries but continue
                    continue
                
                summaries.append(summary_text.strip())
                break  # Success, exit retry loop
                
            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                
                # Edge case: Rate limiting
                if "rate limit" in error_str or "429" in error_str:
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                        time.sleep(wait_time)
                        continue
                    raise ValueError(
                        f"API rate limit exceeded. Please wait a moment and try again. "
                        f"Error: {str(e)}"
                    )
                
                # Edge case: Invalid API key or authentication
                if "api key" in error_str or "authentication" in error_str or "401" in error_str or "403" in error_str:
                    raise ValueError(
                        f"API authentication failed. Please check your GEN_API_KEY in .env file. "
                        f"Error: {str(e)}"
                    )
                
                # Edge case: Network errors
                if "network" in error_str or "connection" in error_str or "timeout" in error_str:
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (2 ** attempt)
                        time.sleep(wait_time)
                        continue
                    raise ValueError(
                        f"Network error while calling API. Please check your internet connection. "
                        f"Error: {str(e)}"
                    )
                
                # Edge case: Content policy violations
                if "safety" in error_str or "policy" in error_str or "blocked" in error_str:
                    raise ValueError(
                        f"Content was blocked by API safety filters. "
                        f"Please check the content and try again. Error: {str(e)}"
                    )
                
                # Edge case: Other API errors - retry if attempts remain
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)
                    time.sleep(wait_time)
                    continue
                else:
                    raise ValueError(
                        f"Error calling summarization API (attempt {attempt + 1}/{max_retries}): {str(e)}"
                    )
        
        # If we exhausted retries, raise the last error
        if last_error and not summaries:
            raise ValueError(f"Failed to summarize chunk after {max_retries} attempts: {str(last_error)}")
    
    # Edge case: No summaries were generated
    if not summaries:
        raise ValueError(
            "Failed to generate any summaries. "
            "This may be due to API errors or content that couldn't be processed."
        )
    
    # Join summaries
    result = "\n".join(summaries)
    
    # Edge case: Final result is empty (shouldn't happen, but safety check)
    if not result or not result.strip():
        raise ValueError("Generated summary is empty. Please try again.")
    
    return result
