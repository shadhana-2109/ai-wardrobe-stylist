import json
import os
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from backend.ai_stylist import (
    analyze_clothing,
    clean_and_save_image,
    generate_matches_and_improvisation,
)

app = FastAPI(title="AI Wardrobe Stylist API")

UPLOAD_DIR = "uploaded_clothes"
DB_FILE = "wardrobe_db.json"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def load_db() -> list[dict]:
    """Load saved wardrobe items from disk."""
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_db(data: list[dict]) -> None:
    """Persist wardrobe items to disk."""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


@app.get("/")
def health_check():
    return {"status": "ok", "items_count": len(load_db())}


@app.post("/upload/")
async def upload_item(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file.")

    item_id = str(uuid.uuid4())[:8]
    save_path = os.path.join(UPLOAD_DIR, f"{item_id}.png")

    image_bytes = await file.read()
    clean_and_save_image(image_bytes, save_path)

    metadata = analyze_clothing(save_path)
    metadata["id"] = item_id
    metadata["image_path"] = save_path

    db = load_db()
    db.append(metadata)
    save_db(db)

    return {"message": "Item scanned successfully", "item": metadata}


@app.get("/wardrobe/")
def get_wardrobe():
    return load_db()


@app.post("/match/")
def match_outfits(occasion: str = Form(...)):
    db = load_db()
    advice = generate_matches_and_improvisation(db, occasion)
    return {"recommendations": advice}