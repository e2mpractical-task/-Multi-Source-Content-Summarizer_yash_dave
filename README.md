# Multi-Source Content Summarizer

A Python application that extracts and summarizes content from multiple sources (DOCX files and YouTube videos) using Google's Gemini AI.

## How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up API key:**
   - Create a `.env` file in the project root
   - Add your Gemini API key:
     ```
     GEN_API_KEY=your_api_key_here
     ```

3. **Run the application:**
   ```bash
   python main.py
   ```

4. **Provide input:**
   - Enter a DOCX file path (e.g., `document.docx` or `C:/path/to/document.docx`)
   - Or enter a YouTube URL (e.g., `https://www.youtube.com/watch?v=VIDEO_ID`)

## Libraries Used

- **python-docx** - DOCX file text extraction
- **youtube-transcript-api** - YouTube video transcript extraction
- **google-genai** - AI-powered text summarization via Gemini API
- **python-dotenv** - Environment variable management
- **validators** - URL validation

## Known Limitations

- **Loom videos**: Not fully supported (returns informational message only)
- **YouTube transcripts**: Requires videos with captions/transcripts enabled
- **API dependency**: Requires valid Gemini API key and internet connection
- **Large files**: Very large content (>1MB) may take significant time to process
- **Input formats**: Currently supports only DOCX files and YouTube URLs

## Improvements with More Time

- **Additional input formats**: PDF, web pages, plain text files, other video platforms
- **Full Loom integration**: Complete transcript extraction for Loom videos
- **Batch processing**: Process multiple files/URLs at once
- **Output options**: Save summaries to file, export in different formats (JSON, Markdown)
- **User interface**: Web-based GUI or desktop application
- **Configurable summarization**: Adjustable summary length and detail level
- **Multi-language support**: Summarize content in different languages
- **Caching**: Store summaries to avoid re-processing same content
- **Progress indicators**: Better visual feedback for long-running operations
