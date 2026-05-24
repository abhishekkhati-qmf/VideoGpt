<div align="center">

<br/>

```
██╗   ██╗██╗██████╗ ███████╗ ██████╗  ██████╗ ██████╗ ████████╗
██║   ██║██║██╔══██╗██╔════╝██╔═══██╗██╔════╝ ██╔══██╗╚══██╔══╝
██║   ██║██║██║  ██║█████╗  ██║   ██║██║  ███╗██████╔╝   ██║   
╚██╗ ██╔╝██║██║  ██║██╔══╝  ██║   ██║██║   ██║██╔═══╝    ██║   
 ╚████╔╝ ██║██████╔╝███████╗╚██████╔╝╚██████╔╝██║        ██║   
  ╚═══╝  ╚═╝╚═════╝ ╚══════╝ ╚═════╝  ╚═════╝ ╚═╝        ╚═╝   
```

**Chat with any YouTube video using AI — grounded in the actual transcript.**

[![Live Demo](https://img.shields.io/badge/🚀%20Live%20Demo-videogptabhi.streamlit.app-FF4B4B?style=for-the-badge)](https://videogptabhi.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Groq](https://img.shields.io/badge/Powered%20by-Groq-F55036?style=for-the-badge)](https://groq.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

<br/>

</div>

---

## What is VideoGPT?

VideoGPT lets you have a real conversation with any YouTube video. Paste a URL, get an instant AI-generated summary, then ask anything — the model answers using only what's actually said in the video, no hallucinations.

> **Try it live → [videogptabhi.streamlit.app](https://videogptabhi.streamlit.app/)**

---

## Key Features

- **Transcript-grounded answers** — every response is anchored to what the video actually says
- **Instant video summary** — generated the moment you paste a URL
- **ChatGPT-style interface** — persistent session history, smooth chat UX
- **Multi-language transcript fallback** — tries `en`, `en-US`, `en-GB`, `hi`, `hi-IN` automatically
- **Timestamp highlights** — key moments extracted and surfaced from the transcript
- **Expandable transcript viewer** — read the full transcript inline
- **Session token tracking** — see prompt and completion token usage per message
- **Clean `.env` configuration** — API keys and model settings never touch the UI

---

## How It Works

```
YouTube URL
    │
    ▼
┌─────────────────────────┐
│  URL Validation &       │
│  Video ID Extraction    │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Transcript Retrieval   │◄── Language fallback (en → hi)
│  with Timestamp Format  │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Groq LLM               │
│  Summary Generation     │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Chat Interface         │◄── Transcript + history window
│  (grounded Q&A)         │    sent with every message
└─────────────────────────┘
```

---

## Project Structure

```
VideoGpt/
├── app.py                    # Streamlit entry point, page layout & runtime config
├── requirements.txt
├── .env                      # API keys & model config (never commit this)
├── .gitignore
├── README.md
├── rag-using-langchain.ipynb # Experimental RAG notebook
└── frontend/
    ├── __init__.py
    ├── backend_adapter.py    # Core video processing + Groq API integration
    ├── components.py         # Reusable UI components
    ├── config.py             # App-level configuration constants
    └── styles.py             # Custom CSS for the premium light-mode UI
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI framework | [Streamlit](https://streamlit.io) |
| LLM provider | [Groq](https://groq.com) (llama-3.3-70b-versatile) |
| Transcript | [youtube-transcript-api](https://pypi.org/project/youtube-transcript-api/) |
| Config | [python-dotenv](https://pypi.org/project/python-dotenv/) |
| Runtime | Python 3.11+ |

---

## Quickstart

### 1. Clone the repo

```bash
git clone https://github.com/abhishekkhati-qmf/VideoGpt.git
cd VideoGpt
```

### 2. Create a virtual environment

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Create a `.env` file in the project root:

```env
# Required
GROQ_API_KEY=your_groq_api_key_here

# Optional — defaults shown below
VIDEOGPT_MODEL=llama-3.3-70b-versatile
VIDEOGPT_TEMPERATURE=0.25
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

The app resolves API keys in this order: `VIDEOGPT_API_KEY` → `GROQ_API_KEY` → `OPENAI_API_KEY`

### 5. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Backend API Contract

`frontend/backend_adapter.py` is the single integration point between the UI and the LLM backend.

### Methods

```python
BackendAdapter.process_video(url: str) -> ProcessResult
BackendAdapter.chat(message: str, context: ...) -> ChatResult
BackendAdapter.chat_stream(...)  # Optional — currently returns None
```

### Dataclasses

```python
@dataclass
class ProcessResult:
    video_id: str
    title: str
    summary: str
    transcript: str

@dataclass
class ChatResult:
    text: str
    prompt_tokens: int
    completion_tokens: int
```

---

## Error Handling

| Scenario | Behavior |
|---|---|
| Invalid YouTube URL | User-friendly validation message |
| Missing `GROQ_API_KEY` | Explicit configuration error shown |
| Transcript unavailable | Descriptive processing error with likely causes |
| Backend exception | Wrapped as `BackendIntegrationError`, surfaced in UI |

---

## Troubleshooting

**Transcript not found**

Some videos have captions disabled, are region-restricted, or only have captions in unsupported languages. The app automatically tries `en`, `en-US`, `en-GB`, `hi`, and `hi-IN`. If none work, the video cannot be processed.

**Module not found errors**

Make sure you're installing into the same Python interpreter that runs Streamlit:

```bash
python -m pip install -r requirements.txt
```

**API failures**

- Verify `GROQ_API_KEY` is set correctly in `.env`
- Confirm the model name is available for your Groq account tier
- Check [status.groq.com](https://status.groq.com) for provider outages

---

## Deployment

The app is deployed on Streamlit Community Cloud.

**Live URL: [https://videogptabhi.streamlit.app/](https://videogptabhi.streamlit.app/)**

To deploy your own instance:

1. Push your repo to GitHub (ensure `.env` is in `.gitignore`)
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo
3. Set `GROQ_API_KEY` (and any optional vars) in the Streamlit secrets manager
4. Deploy — Streamlit handles the rest

For production behind a custom domain, run behind a reverse proxy (nginx/Caddy) with TLS termination and set environment variables via your hosting platform's secrets manager.

---

## Security

- **Never commit `.env`** — it is excluded via `.gitignore`
- Set API keys as environment secrets at your deployment target, not in code
- Rotate any key that has been accidentally exposed
- Add request logging and rate limiting around `BackendAdapter` calls in production

---

## Contributing

PRs and issues are welcome. For significant changes, please open an issue first to discuss what you'd like to change.

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with ❤️ using Streamlit + Groq · [Try the live demo](https://videogptabhi.streamlit.app/)

</div>
