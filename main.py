from detector import detect_input_type
from extractor import extract_docx_text, extract_youtube_transcript, extract_loom_transcript
from summarizer import summarize_text
import sys
import os


def main():
    """Main function with comprehensive error handling."""
    try:
        # Get user input
        try:
            user_input = input("Enter DOCX path or Video URL: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nOperation cancelled by user.")
            sys.exit(0)
        except Exception as e:
            print(f"Error reading input: {str(e)}")
            sys.exit(1)
        
        # Edge case: Empty input
        if not user_input:
            print("Error: No input provided. Please enter a DOCX path or a valid video URL.")
            sys.exit(1)
        
        # Edge case: Input is only whitespace
        if not user_input.strip():
            print("Error: Input contains only whitespace. Please provide a valid DOCX path or video URL.")
            sys.exit(1)
        
        # Detect input type
        try:
            input_type = detect_input_type(user_input)
        except Exception as e:
            print(f"Error detecting input type: {str(e)}")
            sys.exit(1)
        
        # Edge case: Invalid input type
        if input_type == "invalid":
            print(
                f"Error: Unsupported or invalid input: '{user_input}'\n"
                "Please provide one of the following:\n"
                "  - A valid DOCX file path (e.g., document.docx or C:/path/to/document.docx)\n"
                "  - A valid YouTube URL (e.g., https://www.youtube.com/watch?v=VIDEO_ID)\n"
                "  - A valid Loom URL (e.g., https://www.loom.com/share/VIDEO_ID)"
            )
            sys.exit(1)
        
        # Extract content based on input type
        content = None
        try:
            if input_type == "docx":
                # Edge case: Check if file exists before attempting extraction
                if not os.path.exists(user_input):
                    print(f"Error: File not found: '{user_input}'")
                    sys.exit(1)
                
                content = extract_docx_text(user_input)
                
            elif input_type == "youtube":
                content = extract_youtube_transcript(user_input)
                
            elif input_type == "loom":
                content = extract_loom_transcript(user_input)
                # Loom returns a message, not actual content
                print(f"\n{content}")
                sys.exit(0)
            else:
                print(f"Error: Unsupported input type '{input_type}'. Please provide a DOCX, YouTube, or Loom URL.")
                sys.exit(1)
        
        except ValueError as e:
            # ValueError from extractors have good error messages
            print(f"\nError: {str(e)}")
            sys.exit(1)
        except FileNotFoundError as e:
            print(f"\nError: File not found: {str(e)}")
            sys.exit(1)
        except PermissionError as e:
            print(f"\nError: Permission denied: {str(e)}")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            sys.exit(0)
        except Exception as e:
            print(f"\nUnexpected error during content extraction: {str(e)}")
            sys.exit(1)
        
        # Edge case: Content extraction returned None
        if content is None:
            print("Error: Content extraction returned no data.")
            sys.exit(1)
        
        # Edge case: Content is empty or only whitespace
        if not content or not content.strip():
            print("Error: Extracted content is empty. The source may not contain any text content.")
            sys.exit(1)
        
        # Display preview
        print("\n--- EXTRACTED CONTENT (Preview) ---\n")
        preview_length = min(1000, len(content))
        print(content[:preview_length])
        if len(content) > preview_length:
            print(f"\n... ({len(content) - preview_length} more characters)")
        
        # Edge case: Very large content warning
        if len(content) > 1_000_000:  # 1MB
            print(f"\nWarning: Content is very large ({len(content):,} characters). Summarization may take a while...")
        
        # Summarize content
        try:
            print("\n--- GENERATING SUMMARY ---\n")
            summary = summarize_text(content)
            
            # Edge case: Summary is empty
            if not summary or not summary.strip():
                print("Warning: Generated summary is empty. The content may be too short or unclear.")
                sys.exit(1)
            
            print("\n--- SUMMARY ---\n")
            print(summary)
            print("\n" + "="*50)
            print("Summary generation completed successfully!")
            
        except ValueError as e:
            # ValueError from summarizer has good error messages
            print(f"\nError during summarization: {str(e)}")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            sys.exit(0)
        except Exception as e:
            print(f"\nUnexpected error during summarization: {str(e)}")
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
