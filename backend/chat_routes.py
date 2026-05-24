# -----------------------------------
# CHAT ENDPOINT
# -----------------------------------
import traceback

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import pandas as pd
import pandasai as pai
from pandasai_litellm.litellm import LiteLLM
from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()

apikey = os.environ.get('APIKEY')
model = os.environ.get('MODEL')

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Configure LLM once
llm = LiteLLM(model=model,
    api_key=apikey)

pai.config.set({
    "llm": llm
})


# Request body schema
class ChatRequest(BaseModel):
    message: str
    files: list[str]


@router.post("/chat")
def chat_with_files(request: ChatRequest):

    dataframes = []

    # -----------------------------
    # Load selected files
    # -----------------------------
    for filename in request.files:

        file_path = UPLOAD_DIR / filename

        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"{filename} not found"
            )

        extension = file_path.suffix.lower()

        try:

            if extension == ".csv":
                df = pai.read_csv(str(file_path))
                
            elif extension == ".xlsx":
                df = pai.read_excel(str(file_path))

            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {filename}"
                )

            dataframes.append(df)
            print(len(dataframes))

        except Exception as e:

            raise HTTPException(
                status_code=500,
                detail=f"Error loading {filename}: {str(e)}"
            )

    # -----------------------------
    # Ask question
    # -----------------------------
    try:

        # Single dataframe
        if len(dataframes) == 1:

            response = dataframes[0].chat(
                request.message
            )

        # Multiple dataframes
        else:

            response = pai.chat(
                request.message,
                *dataframes
            )

        # -----------------------------
        # Normalize response
        # -----------------------------
        if hasattr(response, "type"):

            if response.type == "chart":

                return {
                    "type": "chart",
                    "content": response.value
                }

            elif response.type == "dataframe":
                df = response.value
                df = df.astype(str)
                return {
                    "type": "dataframe",
                    "content": df.to_dict(
                        orient="records"
                    )
                }

            else:

                return {
                    "type": response.type,
                    "content": response.value
                }

        # Fallback
        return {
            "type": "text",
            "content": str(response)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )