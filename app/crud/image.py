from PIL import Image
from PIL.Image import Resampling
from pathlib import Path
from fastapi import File, UploadFile
from app.schemas.part import PartBase


def image_save(part: PartBase, image:UploadFile = File()):
    part_image = f"{part.shortname}_{part.id}"
    target_width = 600
    target_height = 400

    if image and image.filename:
        ext = Path(image.filename).suffix.lower()
        if ext in [".jpeg", ".jpg", ".png"]:
            img_path = Path(f"static/images/{part_image}.jpg")
            img_path.parent.mkdir(parents=True, exist_ok=True)

            with Image.open(image.file) as img:
                img = img.convert("RGB")
                img = img.resize((target_width, target_height), Resampling.LANCZOS)
                img.save(img_path, format="JPEG", quality=85)
