# Fridge Chef — Engineering Design Doc

**Author:** Eng TBD  
**Status:** Draft v0.1  
**Last updated:** June 5, 2026  
**Reviewers:** TBD  

---

## 1. Summary

We are building Fridge Chef, a single-screen desktop web application styled in the Y2K Dreamcore aesthetic. The system takes a user's text list of ingredients and generates a custom recipe and a retro-anime styled dish photo. The system is split into a Python FastAPI backend and a Vanilla HTML/CSS/JS frontend served statically by FastAPI. The core engineering choice is returning the AI-generated dish photo as a base64-encoded inline string in the main API response payload, and appending Y2K-specific visual modifiers to the Imagen prompt to align the image style with the web UI's holographic layout.

## 2. Assumptions

- **Target scale:** <1,000 DAU for the local workshop/hackathon demo.
- **Latency budget:** Combined p95 <10s (Gemini recipe generation ~2s, Imagen image generation ~5s, network/serialization ~1s).
- **Platform:** Desktop and mobile web browsers (responsive viewport).
- **Cost ceiling:** Running on developer hobby/workshop accounts (free-tier Gemini API keys or Vertex AI credits).
- **Out of scope:** Multi-user databases, recipe history storage, image hosting/CDN, user login.

## 3. Goals & non-goals

**Goals (v1):**
- Take a plain text string of ingredients and sanitize it.
- Call Gemini `gemini-2.5-flash` with structured output config to generate a recipe in JSON format (title, ingredients list, steps).
- Call Imagen `imagen-3.0-generate-002` using the generated recipe title, appending Y2K Dreamcore style modifiers, to create a retro-anime style dish image.
- Return the recipe details and the base64-encoded dish image in a single API payload.
- Serve the HTML, CSS, and JS static assets directly from the FastAPI server.

**Non-goals (v1):**
- Real-time image generation streaming (the image is generated and returned as a single block).
- User authentication and persistent user histories.
- High Availability (HA) deployments (designed to run locally on `uvicorn` / `uv`).

## 4. Architecture

```mermaid
flowchart TD
  Client[Web Browser Frontend] -->|POST /api/generate| API[FastAPI Server]
  API -->|Gemini API Call| TextModel[(Gemini 2.5 Flash)]
  API -->|Imagen API Call| ImageModel[(Imagen 3.0 Generate)]
  TextModel -->|Structured JSON Recipe| API
  API -->|Y2K Modifiers + Recipe Title Prompt| ImageModel
  ImageModel -->|Raw Image Bytes| API
  API -->|JSON + Base64 Image| Client
```

**What's here:**
- **Web Browser Frontend** — Vanilla HTML/CSS/JS. Handles text input, the Y2K download progress bar loading state, and recipe/image rendering inside float-chrome windows.
- **FastAPI Server** — Serves static files and provides the `/api/generate` POST route.
- **Google GenAI SDK Clients** — Interacts with `gemini-2.5-flash` for structured text and `imagen-3.0-generate-002` for image generation.

**What's deliberately NOT here:**
- **No external Database** — Session states are fully client-side (persisted in browser `localStorage`).
- **No external Storage Buckets (e.g., S3/GCS)** — Image files are converted to base64 strings immediately upon generation rather than being stored as files.

## 5. Key components

### 1. API Controller
- **Responsibility:** Receives ingredient payloads, triggers the Gemini client, and orchestrates recipe/image generation.
- **Tech choice:** FastAPI (Python)
- **Why this choice:** Extremely fast startup, native support for async routes, automatic Pydantic validation, and matches the workshop's reference architecture.
- **Interface:** Exposes `POST /api/generate` and `GET /api/health`.

### 2. Recipe Generator
- **Responsibility:** Feeds the ingredient list to Gemini using a custom system prompt and returns validated recipe JSON.
- **Tech choice:** `google-genai` SDK (`gemini-2.5-flash`)
- **Why this choice:** High speed, low latency, and robust support for JSON schemas.
- **Interface:** `generate_recipe(ingredients: str) -> dict`

### 3. Image Generator
- **Responsibility:** Generates an appetite-inducing photo of the dish matching the Y2K Dreamcore aesthetic.
- **Tech choice:** `google-genai` SDK (`imagen-3.0-generate-002`)
- **Why this choice:** First-party integration with the GenAI SDK.
- **Interface:** `generate_dish_image(recipe_title: str) -> str` (returns base64 string)

## 6. Data model

### Internal API Types (Pydantic / TypeScript)

```typescript
type RecipeResponse = {
  title: string;
  cookingTime: string;
  ingredients: string[];
  instructions: string[];
  imageB64: string; // Base64 data URI of the generated dish image
  servings: string;
  cyberIntro: string; // Warm introductory remark in cyber-chef's voice (lowercase + sparkles)
};
```

```python
class RecipeRequest(BaseModel):
    ingredients: str
```

## 7. API surface

### `POST /api/generate`

- **Input:**
  ```json
  { "ingredients": "eggs, cheese, spinach" }
  ```
- **Output:**
  ```json
  {
    "title": "✦ Cyber-Chef's Fluffy Cheddar & Spinach Omelet ✦",
    "cookingTime": "15 mins",
    "ingredients": ["3 large eggs", "1/2 cup fresh spinach", "1/4 cup shredded cheddar", "1 tsp butter"],
    "instructions": [
      "Melt the butter in a pan over medium heat.",
      "Whisk eggs and pour them into the pan, swirling to cover the bottom.",
      "Gently sprinkle cheese and spinach over one half.",
      "Fold, cook for 2 more minutes, and slide onto a warm plate, dear!"
    ],
    "imageB64": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
    "servings": "1 serving",
    "cyberIntro": "✦ ready for cooking! let's download this warm omelet recipe together... ✦"
  }
  ```
- **Errors:**
  - `400 Bad Request` — Input empty or under 3 characters.
  - `500 Internal Server Error` — Gemini API timeout, parsing failure, or image generation failure.
- **Latency budget:** 10 seconds total.

---

## 8. Key trade-offs (with rejected alternatives)

### Decision: Image serving approach
- **Chose:** Base64-encoded inline string in the JSON response payload.
- **Considered:** Local file system storage with static URL serving, Cloud storage upload (GCS/S3).
- **Why we picked this:** Storing images locally requires a persistent volume, directories, cleanup scripts to prevent disk bloat, and endpoint security. Cloud storage adds dependency complexity and credential setup. A base64 inline string is simple, stateless, and lightweight for the scale of this project.

### Decision: Sequential vs. Parallel AI calls
- **Chose:** Sequential (Text Recipe first, then Image based on the generated recipe).
- **Considered:** Parallel calls (sending the raw ingredients text to both text and image models concurrently).
- **Why we picked this:** Running them in parallel means the image generation prompt cannot benefit from the detailed recipe name and ingredients that the text model comes up with. Generating the recipe first allows us to feed a highly specific prompt (e.g., "A close-up shot of Grandma's Fluffy Cheddar & Spinach Omelet served on a warm plate") to Imagen, ensuring the visual image actually matches the recipe.

---

## 9. Risks & unknowns

- **Model Rate Limits** — High likelihood during a workshop environment. Mitigated by using a fresh developer API key and displaying a friendly Y2K error popup (`!! SYSTEM HICCUP — try again ?`).
- **Imagen Latency** — Image generation takes 4-6 seconds, which might make the client feel unresponsive. Mitigated by employing a Y2K download progress bar popup window.

---

## 10. Testing strategy

We will use `pytest` for all python tests in the `tests/` directory.

### Unit tests (must have):
- `clean_ingredients_input(raw_input: str)`:
  - Test that it trims extra white spaces and removes HTML/script tags.
  - Test that it throws a validation error for empty or very short strings.
- `parse_gemini_recipe_json(response_text: str)`:
  - Test that it successfully parses standard Gemini JSON responses.
  - Test that it falls back gracefully with default recipe text if fields are missing.
- `generate_image_prompt(recipe_title: str)`:
  - Test that it appends specific Y2K Dreamcore base modifiers: `Y2K dreamcore aesthetic, holographic chrome ambient, soft pastel gradient background, sparkle particle overlay, anime line art with soft glow, semi-transparent floating UI window frame visible, millennium mall atmosphere, vivid but soft colors, dreamy lighting, nostalgic optimism, high quality` to the generated title to ensure Imagen outputs the correct aesthetic.

### Integration tests (one per happy path):
- **Happy Path Recipe Generation**:
  - Mock the Gemini content client and Imagen client.
  - POST `/api/generate` with valid parameters.
  - Assert status code is 200, output is valid JSON, and `imageB64` prefix is correct.
- **Input Error Handling**:
  - POST `/api/generate` with empty payload.
  - Assert status code is 400 with a user-friendly detail message.
- **API Failure Resilience**:
  - Mock the Gemini client to raise a client error.
  - POST `/api/generate`.
  - Assert status code is 500 with a custom Y2K system error response.

### Deliberately not tested:
- Actual content style of the generated image (visual validation will be manual).
- Accuracy of the recipe's cooking instructions (we test structure, not whether the recipe makes culinary sense).
- Layout shifts or font rendering in browser engines.

---

## 11. Rollout & monitoring

- **Rollout:** Run locally via `uv run uvicorn main:app` for debugging, followed by sharing local network URLs with colleagues in the workshop space.
- **Monitoring:** Log generation latencies and HTTP 500 rates to standard stdout logs.

## 12. Cost & capacity

- **Per-user cost:** ~1 cent per generation (Gemini 2.5 Flash input/output is negligible; Imagen 3.0 generation is ~$0.01 per call).
- **Monthly budget for v1 (50 active demo users, 10 calls each):** ~$5.00 total.
- **10x Scale Bottleneck:** Rate limits on the Gemini API developer tier. Reached at ~15 requests per minute. Resolution would require upgrading to a paid tier.

## 13. Open questions

- [ ] Can we cache requests locally if the exact same ingredients string is entered within a short window?
- [ ] Is there an easy way to export the recipe format to plain text/markdown?

## 14. Out of scope (will not do)

- **No Auth / User profiles** — keeping it stateless.
- **No PDF generation** — out of scope; users can print the webpage if needed.
