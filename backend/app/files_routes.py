# main.py

from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import os

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB


# -----------------------------------
# HEALTH CHECK
# -----------------------------------
@router.get("/")
def home():
    return {"message": "AI Data Chat Backend Running"}


# -----------------------------------
# UPLOAD FILE
# -----------------------------------
@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    allowed_extensions = [".csv", ".xlsx"]

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only CSV and XLSX files are allowed"
        )

    contents = await file.read()

    file_size = len(contents)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds 100 MB limit"
        )

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        buffer.write(contents)

    return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "size_mb": round(file_size / (1024 * 1024), 2),
    }


# -----------------------------------
# LIST FILES
# -----------------------------------
@router.get("/files")
def list_uploaded_files():

    files = []

    for file in UPLOAD_DIR.iterdir():

        if file.is_file():

            files.append({
                "filename": file.name,
                "extension": file.suffix,
                "size_mb": round(
                    file.stat().st_size / (1024 * 1024), 2
                )
            })

    return {
        "total_files": len(files),
        "files": files
    }


# -----------------------------------
# DELETE FILE
# -----------------------------------
@router.delete("/files/{filename}")
def delete_file(filename: str):

    file_path = UPLOAD_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    os.remove(file_path)

    return {
        "message": f"{filename} deleted successfully"
    }


# -----------------------------------
# FILE PREVIEW
# -----------------------------------
@router.get("/files/{filename}/preview")
def preview_file(filename: str):

    import pandas as pd

    file_path = UPLOAD_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    extension = file_path.suffix.lower()

    try:

        if extension == ".csv":
            df = pd.read_csv(file_path)

        elif extension == ".xlsx":
            df = pd.read_excel(file_path)

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type"
            )

        df = df.astype(str)
        return {
            "filename": filename,
            "rows": len(df),
            "columns": list(df.columns),
            "dtypes": {
                col: str(dtype)
                for col, dtype in df.dtypes.items()
            },
            
            "preview": df.head(5).to_dict(
                orient="records"
            )
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
