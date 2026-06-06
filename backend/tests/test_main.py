import pytest
from fastapi.testclient import TestClient
from main import app, clean_ingredients_input, parse_gemini_recipe_json, generate_image_prompt

client = TestClient(app)

# ========================
# UNIT TESTS
# ========================

def test_clean_ingredients_input():
    # Trims extra white spaces and removes HTML/script tags
    assert clean_ingredients_input("  eggs, <script>alert(1)</script> cheese  ") == "eggs, alert(1) cheese"
    
    # Validation error for empty or very short strings
    with pytest.raises(ValueError, match="Input cannot be empty"):
        clean_ingredients_input("   ")
    with pytest.raises(ValueError, match="Input too short"):
        clean_ingredients_input("a ")

def test_parse_gemini_recipe_json():
    # Successfully parses standard Gemini JSON responses
    valid_json = '```json\n{"title": "Test", "ingredients": ["1", "2"], "instructions": ["mix"], "cyberIntro": "✦ hello ✦"}\n```'
    parsed = parse_gemini_recipe_json(valid_json)
    assert parsed["title"] == "Test"
    assert parsed["cyberIntro"] == "✦ hello ✦"
    
    # Falls back gracefully with default recipe text if fields are missing or corrupt
    corrupt_json = "This is not json at all"
    parsed_fallback = parse_gemini_recipe_json(corrupt_json)
    assert parsed_fallback["title"] == "✦ Cyber-Chef's Digital Surprise ✦"
    assert "Data bits" in parsed_fallback["ingredients"]

def test_generate_image_prompt():
    # Appends specific Y2K Dreamcore base modifiers
    prompt = generate_image_prompt("Neon Noodles")
    assert "Neon Noodles" in prompt
    assert "Y2K dreamcore aesthetic" in prompt
    assert "holographic chrome" in prompt

# ========================
# INTEGRATION TESTS
# ========================

@pytest.fixture
def mock_genai_client(monkeypatch):
    class MockImage:
        image_bytes = b"fakeimagebytes"
        
    class MockGeneratedImage:
        image = MockImage()

    class MockImagesResponse:
        generated_images = [MockGeneratedImage()]

    class MockContentResponse:
        text = '{"title": "Mock Title", "ingredients": ["eggs"], "instructions": ["mix"], "cyberIntro": "✦ hello ✦"}'

    class MockModels:
        def generate_content(self, *args, **kwargs):
            return MockContentResponse()
            
        def generate_images(self, *args, **kwargs):
            return MockImagesResponse()

    class MockClient:
        models = MockModels()

    def mock_create_client():
        return MockClient()

    monkeypatch.setattr("main._create_client", mock_create_client)


def test_happy_path_recipe_generation(mock_genai_client):
    response = client.post("/api/generate", json={"ingredients": "eggs, cheese"})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Mock Title"
    assert data["imageB64"].startswith("data:image/jpeg;base64,")

def test_input_error_handling():
    # POST /api/generate with empty payload -> 400
    response = client.post("/api/generate", json={"ingredients": ""})
    assert response.status_code == 400
    assert "cannot be empty" in response.json()["detail"].lower()

def test_client_initialization_failure(monkeypatch):
    def mock_create_client_fail():
        raise Exception("Missing API Key")

    monkeypatch.setattr("main._create_client", mock_create_client_fail)
    
    response = client.post("/api/generate", json={"ingredients": "eggs, cheese"})
    assert response.status_code == 500
    assert "initialization failed" in response.json()["detail"].lower()

def test_api_failure_resilience(monkeypatch):
    class MockModelsCrash:
        def generate_content(self, *args, **kwargs):
            raise Exception("Gemini API down")

    class MockClientCrash:
        models = MockModelsCrash()

    def mock_create_client_crash():
        return MockClientCrash()

    monkeypatch.setattr("main._create_client", mock_create_client_crash)
    
    response = client.post("/api/generate", json={"ingredients": "eggs, cheese"})
    assert response.status_code == 500
    assert "failed" in response.json()["detail"].lower()
