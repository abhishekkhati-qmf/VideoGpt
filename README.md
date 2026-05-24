# VideoGPT

Production-ready Streamlit application to chat with YouTube videos using transcript-grounded AI responses.

## Overview

VideoGPT provides an end-to-end flow:

1. User pastes a YouTube URL.
2. App fetches transcript (with language fallback).
3. Groq model generates summary and answers.
4. User chats with the video content in a ChatGPT-style interface.

## Key Features

- Premium light-mode AI SaaS UI with custom CSS.
- Centered layout (no sidebar).
- Transcript ingestion with fallback language support (`en`, `en-US`, `en-GB`, `hi`, `hi-IN`).
- Video summary generation using Groq chat completion.
- Transcript-grounded chat responses.
- Session-persistent chat history and token usage tracking.
- Expandable transcript viewer and extracted timestamp highlights.
- `.env`-driven configuration (API key/model/temperature hidden from UI).

## Project Structure

```text
VideoGpt/
├─ app.py
├─ requirements.txt
├─ .env
├─ .gitignore
├─ README.md
├─ rag-using-langchain.ipynb
└─ frontend/
   ├─ __init__.py
   ├─ backend_adapter.py
   ├─ components.py
   ├─ config.py
   └─ styles.py
```

Notes:
- Runtime frontend + page styling are currently managed in `app.py`.
- Core video processing and chat backend integration is in `frontend/backend_adapter.py`.

## Tech Stack

- Python 3.11+
- Streamlit
- Groq Python SDK
- youtube-transcript-api
- python-dotenv

## Configuration

Create/update `.env` in the project root.

Required:

```env
GROQ_API_KEY=your_real_groq_api_key
```

Optional:

```env
VIDEOGPT_MODEL=llama-3.3-70b-versatile
VIDEOGPT_TEMPERATURE=0.25
```

Fallback keys supported by the app:

- `VIDEOGPT_API_KEY`
- `GROQ_API_KEY`
- `OPENAI_API_KEY`

Resolution order is exactly as listed above.

## Local Development

### 1. Create virtual environment (recommended)

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Run app

```powershell
streamlit run app.py
```

### 4. Open in browser

Use the local URL printed in terminal (typically `http://localhost:8501`, or next available port).

## How Processing Works

1. URL validation and YouTube video ID extraction.
2. Transcript retrieval from YouTube.
3. Language fallback attempts for transcript retrieval.
4. Transcript formatting with timestamps.
5. Groq summary generation.
6. Chat prompt construction using transcript + recent conversation window.

## Backend Module Contract

`frontend/backend_adapter.py` exposes:

- `BackendAdapter.process_video(...) -> ProcessResult`
- `BackendAdapter.chat(...) -> ChatResult`
- `BackendAdapter.chat_stream(...)` (optional, currently returns `None`)

Dataclasses:

- `ProcessResult`: `video_id`, `title`, `summary`, `transcript`
- `ChatResult`: `text`, `prompt_tokens`, `completion_tokens`

## Error Handling Behavior

- Invalid URL -> user-friendly validation message.
- Missing API key in `.env` -> explicit configuration error.
- Transcript unavailable -> descriptive processing error.
- Backend exceptions -> wrapped as `BackendIntegrationError` and shown in UI.

## Troubleshooting

### Transcript not found for a video

Possible causes:

- Video has captions disabled.
- Video is region-restricted.
- Captions are only in unsupported language codes.

Current fallback includes English and Hindi language variants.

### Module not found errors

Reinstall in the same Python interpreter used to run Streamlit:

```powershell
python -m pip install -r requirements.txt
```

### API failures

Check:

- `GROQ_API_KEY` is valid in `.env`.
- Chosen model is available for your Groq account.
- Network connectivity and provider status.

## Security Notes

- Never commit real API keys.
- `.env` is excluded via `.gitignore`.
- Rotate keys if they are exposed.

## Production Notes

- Run behind a reverse proxy for custom domain/TLS.
- Set environment variables securely at deployment target.
- Add request logging/monitoring around backend adapter calls.
- Pin dependency versions in `requirements.txt` for reproducible builds.

## License

Add your preferred license here (for example: MIT).
