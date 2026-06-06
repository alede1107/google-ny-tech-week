# ✦ Fridge Chef ✦

Turn the random ingredients in your fridge into a custom recipe and a dreamy, AI-generated photo of the finished dish — all wrapped in a Y2K Dreamcore aesthetic that feels like downloading a rare program in 2003.

## What It Does

You type in whatever ingredients you have (e.g. "leftover rice, an egg, some soy sauce"), hit **COOK!**, and the app:

1. Sends your ingredients to **Gemini 2.5 Flash**, which generates a full recipe (title, ingredients list, step-by-step instructions) in the voice of **✦ cyber-chef ✦** — a digital culinary companion from a millennium-mall desktop.
2. Takes the recipe title and generates a styled dish photo using **Imagen 4.0**, complete with Y2K Dreamcore visual modifiers (holographic chrome, pastel gradients, anime line art).
3. Returns everything in a single response and displays it inside frosted-glass Chrome Windows on a shimmering holographic background.

No accounts, no databases, no history — just one screen, one recipe, one vibe.

## Prerequisites

- [Python 3.13+](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (Python package manager)
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com)

## Setup

1. **Clone the repo** and navigate to the project:

   ```bash
   git clone <repo-url>
   cd codingjam-fridge-chef
   ```

2. **Install backend dependencies:**

   ```bash
   cd backend
   uv sync
   ```

3. **Configure your API key:**

   Copy the example env file and add your Gemini API key:

   ```bash
   cp .env.example .env
   ```

   Then edit `.env`:

   ```env
   GEMINI_API_KEY=your_api_key_here
   GOOGLE_CLOUD_PROJECT=your-gcp-project-id
   GOOGLE_CLOUD_LOCATION=us-central1
   ```

   > **Note:** Only `GEMINI_API_KEY` is required. The `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` variables are only used if you want to authenticate via Vertex AI instead.

## Running the Dev Server

From the `backend/` directory:

```bash
uv run uvicorn main:app --reload
```

This starts the FastAPI server at **http://localhost:8000**. The backend serves the frontend static files automatically — no separate frontend server needed. Just open the URL in your browser.

## Project Structure

```
codingjam-fridge-chef/
├── backend/
│   ├── main.py          # FastAPI server — API routes, Gemini/Imagen clients
│   ├── prompts.py       # System prompt and Y2K image style modifiers
│   ├── .env             # Your local API key config (not committed)
│   ├── .env.example     # Template for .env
│   ├── pyproject.toml   # Python dependencies
│   └── tests/           # pytest unit & integration tests
├── frontend/
│   ├── index.html       # Single-page HTML shell
│   ├── style.css        # Y2K Dreamcore styling
│   └── app.js           # Client-side logic (fetch, rendering, progress bar)
├── product.md           # Product design doc
├── ui.md                # UX/UI design doc
├── engineering.md       # Engineering design doc
└── BRIEF.md             # Original project brief
```

## Design Documentation

The following design docs are the **source of truth** for understanding the system. Read them to understand the product vision, UI decisions, and technical architecture:

| Doc | What It Covers |
|---|---|
| [product.md](product.md) | Who this is for, the user journey, what we're building (and not building), success metrics |
| [ui.md](ui.md) | Visual design system, screen specs, component details, typography, color palette, accessibility |
| [engineering.md](engineering.md) | Architecture, API surface, data model, key trade-offs, testing strategy, cost estimates |

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/generate` | Accepts `{ "ingredients": "..." }`, returns recipe JSON with base64 dish image |
| `GET` | `/api/health` | Returns `{ "status": "sunny" }` |

## Running Tests

```bash
cd backend
uv run pytest
```
