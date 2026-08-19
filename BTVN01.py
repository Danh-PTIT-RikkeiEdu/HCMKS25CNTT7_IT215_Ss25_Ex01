import re
import uuid
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile

app = FastAPI()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
ALLOWED_COURSES = [
    "Python Basic",
    "FastAPI",
    "Data Analysis",
]
ALLOWED_AVATAR_TYPES = ["image/jpeg", "image/png"]
ALLOWED_AVATAR_EXTENSIONS = [".jpg", ".jpeg", ".png"]
MAX_AVATAR_SIZE = 2 * 1024 * 1024
PHONE_PATTERN = re.compile(r"^\d{10}$")


@app.post("/students/register")
async def register_student(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    course: str = Form(...),
    avatar: UploadFile = File(...),
):
    full_name = full_name.strip()
    if not full_name:
        raise HTTPException(status_code=400, detail="Full name is required")

    if "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email")

    if not PHONE_PATTERN.match(phone):
        raise HTTPException(status_code=400, detail="Invalid phone number")

    if course not in ALLOWED_COURSES:
        raise HTTPException(status_code=400, detail="Course is not available")

    extension = Path(avatar.filename).suffix.lower()
    if avatar.content_type not in ALLOWED_AVATAR_TYPES or extension not in ALLOWED_AVATAR_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Avatar must be JPG or PNG")

    content = await avatar.read()
    if len(content) > MAX_AVATAR_SIZE:
        raise HTTPException(status_code=413, detail="Avatar size must not exceed 2MB")

    new_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / new_filename

    with open(file_path, "wb") as file:
        file.write(content)

    return {
        "success": True,
        "message": "Registration successful",
        "data": {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "course": course,
            "avatar": str(file_path),
        },
    }
