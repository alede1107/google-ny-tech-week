import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google import genai
from google.genai import types

from prompts import SYSTEM_PROMPT, Y2K_IMAGE_MODIFIERS

app = FastAPI(title="Fridge Chef")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RecipeRequest(BaseModel):
    ingredients: str

def clean_ingredients_input(raw_input: str) -> str:
    """Trims whitespace, removes HTML tags, and ensures length."""
    if not raw_input or not raw_input.strip():
        raise ValueError("Input cannot be empty.")
    
    # Remove HTML tags using simple regex
    clean_text = re.sub(r'<[^>]+>', '', raw_input)
    clean_text = clean_text.strip()
    
    if len(clean_text) < 3:
        raise ValueError("Input too short.")
        
    return clean_text

def parse_gemini_recipe_json(response_text: str) -> dict:
    """Validates and parses the Gemini JSON output."""
    text = response_text.strip()
    if text.startswith("```"):
        # Strip markdown fences
        text = text.split("\n", 1)[-1]
        if text.rfind("```") != -1:
            text = text[:text.rfind("```")]
        text = text.strip()
    
    # Strip any potential prefix/suffix that isn't JSON
    start_idx = text.find("{")
    end_idx = text.rfind("}")
    if start_idx != -1 and end_idx != -1:
        text = text[start_idx:end_idx+1]
        
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        # Fallback — re-raise so the caller returns a 500 with a real error
        raise ValueError("Failed to parse recipe JSON from model response.")
    
    # Ensure required fields
    if "title" not in data:
        data["title"] = "✦ Cyber-Chef's Digital Surprise ✦"
    if "ingredients" not in data or not isinstance(data["ingredients"], list):
        data["ingredients"] = []
    if "instructions" not in data or not isinstance(data["instructions"], list):
        data["instructions"] = []
    if "cyberIntro" not in data:
        data["cyberIntro"] = "✦ ready for cooking ✦"
        
    return data

def generate_image_prompt(recipe_title: str) -> str:
    """Appends Y2K Dreamcore modifiers to the recipe title."""
    return f"A close-up shot of {recipe_title} served on a warm plate. {Y2K_IMAGE_MODIFIERS}"

def _create_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    return genai.Client(
        vertexai=True,
        project=os.getenv("GOOGLE_CLOUD_PROJECT"),
        location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
    )

@app.post("/api/generate")
async def generate(request: RecipeRequest):
    try:
        clean_text = clean_ingredients_input(request.ingredients)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    try:
        client = _create_client()
    except Exception as e:
        print(f"Client creation error: {e}")
        raise HTTPException(status_code=500, detail="Initialization failed (Missing API Key).")
    
    # 1. Generate text recipe
    try:
        user_prompt = f"Ingredients: {clean_text}"
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
                response_mime_type="application/json",
            ),
        )
        recipe_data = parse_gemini_recipe_json(response.text)
    except Exception as e:
        print(f"Recipe Generation error: {e}")
        raise HTTPException(status_code=500, detail="Recipe generation failed — please try again.")
        
    # 2. Generate dish image
    try:
        image_prompt = generate_image_prompt(recipe_data["title"])
        img_response = client.models.generate_images(
            model="imagen-4.0-fast-generate-001",
            prompt=image_prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                output_mime_type="image/jpeg",
                aspect_ratio="1:1"
            )
        )
        
        # Get base64 string
        import base64
        image_bytes = img_response.generated_images[0].image.image_bytes
        b64_str = base64.b64encode(image_bytes).decode("utf-8")
        recipe_data["imageB64"] = f"data:image/jpeg;base64,{b64_str}"
        
    except Exception as e:
        print(f"Image Generation error: {e}")
        # Soft fallback if image fails but text works
        recipe_data["imageB64"] = ""

    return recipe_data

@app.get("/api/health")
async def health():
    return {"status": "sunny"}

# Mount frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
