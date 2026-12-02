import json
import os
from io import BytesIO

from dotenv import load_dotenv
from google import genai
from PIL import Image
from pydantic import BaseModel
from rembg import remove

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class ClothingMetadata(BaseModel):
    category: str        # e.g., Dress, Top, Bottom, Outerwear, Footwear
    primary_color: str
    pattern: str         # e.g., Solid, Floral, Striped, Checked
    formality: str       # e.g., Casual, Office, Party, Festive
    description: str     # Short visual description of fit, cut, length, or fabric look


def clean_and_save_image(image_bytes: bytes, save_path: str) -> str:
    """Remove the background from an uploaded image and save it as a PNG."""
    input_image = Image.open(BytesIO(image_bytes))
    output_image = remove(input_image)
    output_image.save(save_path, format="PNG")
    return save_path


def analyze_clothing(image_path: str) -> dict:
    """Extract structured clothing attributes from a cleaned image using Gemini."""
    img = Image.open(image_path)
    prompt = (
        "Analyze this clothing item. Identify its category, primary color, "
        "pattern, formality level, and a concise visual description."
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[img, prompt],
        config={
            "response_mime_type": "application/json",
            "response_schema": ClothingMetadata,
        },
    )
    return json.loads(response.text)


def generate_matches_and_improvisation(wardrobe: list, occasion: str) -> str:
    """Match items in the user's wardrobe and provide styling improvisations."""
    if len(wardrobe) < 2:
        return "Upload at least 2 clothing items to generate outfit matches and improvisation tips!"

    prompt = f"""
    You are a practical personal fashion stylist. Here is the user's current wardrobe in JSON:
    {json.dumps(wardrobe, indent=2)}

    Occasion: {occasion}

    Tasks:
    1. Match compatible items from the wardrobe above into 1–2 outfits suited for the occasion (or highlight a standout dress and pair it with complementary pieces/layers from the wardrobe).
    2. Provide an **Improvisation Guide** explaining concrete ways to improvise and restyle the look—such as layering, tucking or knotting, belt styling, sleeve adjustments, or simple items/accessories that would give the outfit a fresh twist.
    Keep the advice specific to the items listed and easy to follow.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text