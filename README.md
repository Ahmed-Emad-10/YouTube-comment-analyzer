# 🎯 YouTube Comment Analyzer

A multi-agent AI pipeline that scrapes YouTube comments and turns raw audience feedback into a structured, human-readable report — powered by NLP and Gen AI agents, served through a FastAPI endpoint with a Streamlit UI.

---

## What it does

Paste any YouTube URL and the pipeline will:

- **Scrape** all comments from the video
- **Topic Modeling** — clusters comments into topics using BERTopic and generates human-readable labels via AI
- **Sentiment Analysis** — classifies every comment as positive, neutral, or negative using a HuggingFace transformer model
- **Insight Extraction** — a Gen AI agent reads the positive comments and extracts what resonates with the audience
- **Complaint Detection** — a Gen AI agent reads the negative comments and surfaces recurring issues
- **Report Generation** — a final agent synthesizes everything into a clean markdown report

---

## Architecture

```
Streamlit UI (app.py)
      │  POST /analyze
      ▼
FastAPI (main.py)
      │
      ▼
scrape()
   ├── topic_modeling() ──▶ TopicLabelingCrew ─────────┐
   │                                                   │
   └── sentiment_analysis()                            │
           ├── InsightExtractorCrew ───────────────────┤
           └── ComplaintDetectorCrew ──────────────────┤
                                                       ▼
                                   and_() ──▶ ReportWriterCrew ──▶ markdown report
```

Orchestrated with **CrewAI Flows** — two parallel branches run after scraping, and the report writer only triggers when all 3 crews are done. The Flow runs behind a single FastAPI endpoint, and the Streamlit UI calls that endpoint.

---

## API

### `POST /analyze`

**Request**
```json
{ "video_url": "https://www.youtube.com/watch?v=..." }
```

**Response**
```json
{
  "video_url": "https://www.youtube.com/watch?v=...",
  "report": "# YouTube Comment Analysis Report\n..."
}
```

| Status | Meaning |
|---|---|
| `200` | Report generated |
| `400` | `video_url` is empty |
| `500` | The pipeline failed (the error message is in `detail`) |

> The request stays open until the whole pipeline finishes, which can take several minutes. Use a long client timeout.

Interactive docs are available at `http://localhost:8000/docs` once the API is running.

---

## Project Structure

```
yt_comment_analyzer/
├── scraper/
│   └── youtube_scraper.py       # Fetches comments from YouTube
├── nlp/
│   ├── sentiment_analysis.py    # HuggingFace sentiment analysis
│   └── topic_modeling.py        # BERTopic topic modeling
├── crews/
│   ├── config/
│   │   ├── agents.yaml          # Agent definitions
│   │   └── tasks.yaml           # Task definitions
│   ├── topic_labeling_crew.py
│   ├── insight_extractor_crew.py
│   ├── complaint_detector_crew.py
│   └── report_writer_crew.py
├── output/                      # Generated reports (git-ignored)
├── app.py                       # Streamlit UI (calls the API)
├── main.py                      # CrewAI Flow + FastAPI app
└── requirements.txt
```

---

## Stack

| Layer | Tool |
|---|---|
| Orchestration | CrewAI Flows |
| API | FastAPI + Uvicorn |
| LLM | `nemotron-3.5-bolt-e4b` |
| Sentiment Analysis | HuggingFace Transformers (`cardiffnlp/twitter-roberta-base-sentiment-latest`) |
| Topic Modeling | BERTopic |
| Scraping | youtube-comment-downloader |
| UI | Streamlit |

---

## Getting Started

### 1. Prerequisites

- Python 3.10+
- An API key for the provider that serves `nemotron-3.5-bolt-e4b`

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment

Create a `.env` file in the root and add your LLM provider's API key:
```
<YOUR_PROVIDER_API_KEY_VARIABLE>=your-key-here
```

### 4. Start the API

```bash
uvicorn main:app --port 8000
```

### 5. Start the Streamlit UI

In a second terminal:

```bash
streamlit run app.py
```

By default the UI calls `http://localhost:8000/analyze`. To point it at a different address, set the `API_URL` environment variable before launching Streamlit.

### Or call the API directly

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://www.youtube.com/watch?v=..."}'
```

---

## Output

The report returned by the API contains:

1. **Overview** — total comments, sentiment breakdown
2. **Topic Breakdown** — labeled topics with comment counts
3. **What Viewers Love** — insights from positive feedback
4. **Viewer Complaints** — patterns from negative feedback
5. **Recommendations** — actionable suggestions based on the analysis

---

## Notes

- Each API request creates its own Flow instance, so concurrent requests never share state
- Comments are truncated to 512 tokens before sentiment analysis to stay within model limits
- BERTopic filters out noise comments (topic = -1) before passing to the AI crew
