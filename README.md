# DataChat AI

A conversational data analytics application that lets you upload CSV or Excel files, preview their contents, and ask natural language questions about your data using PandasAI and a LLM backend.

## Overview

DataChat AI combines a **FastAPI backend** and a **Streamlit frontend** to provide an end-to-end workflow for exploring datasets without writing SQL or Python code.

The application is designed for:

- **Uploading structured datasets** (CSV and XLSX)
- **Previewing file schema and sample rows**
- **Asking questions in plain English** about the uploaded data
- **Receiving AI-generated insights**, summaries, and charts
- **Viewing responses in a polished web UI**

This makes it useful for quick exploratory analysis, business reporting, and lightweight data conversations with non-technical users.

## What this project does

### Core capabilities

- Uploads and stores CSV/XLSX files in the `uploads/` directory
- Lists uploaded files and shows file metadata
- Previews dataset columns, row count, data types, and sample records
- Sends selected datasets and a natural-language prompt to the backend
- Uses PandasAI + LiteLLM to generate answers based on your data
- Returns normalized responses for:
  - **text** answers
  - **dataframe-like results**
  - **chart outputs**
- Renders responses directly in the Streamlit interface

### Example use cases

- "Which department has the highest average salary?"
- "Show me the top 5 customers by revenue"
- "Compare sales by region"
- "Generate a chart for monthly revenue trends"

## Project architecture

The current architecture is split into two layers:

1. **Backend API** using FastAPI
2. **Frontend UI** using Streamlit

The architecture image in this repository shows the full flow:

![Architecture overview](architecture.png)

### Architecture highlights

- The **Streamlit app** is the user-facing interface.
- The **FastAPI backend** exposes `/api/upload`, `/api/files`, `/api/files/{filename}`, `/api/files/{filename}/preview`, and `/api/chat`.
- Uploaded data is stored in `uploads/` and later loaded by PandasAI for queries.
- PandasAI is connected to a LiteLLM-powered model using configuration from `.env`.

## App UI

The UI screenshot illustrates the intended user experience:

![App UI](app_ui.png)

### UI sections shown in the screenshot

- **Upload area** for CSV/XLSX files
- **Uploaded files panel** with preview and delete controls
- **Dataset preview** section for schema/sample rows
- **Chat panel** for asking questions about the selected data
- **Conversation history** for previous prompts and responses

## Repository structure

- `backend/app/main.py` – FastAPI application entrypoint and router registration
- `backend/app/files_routes.py` – file upload, listing, delete, and preview endpoints
- `backend/app/chat_routes.py` – chat endpoint that loads datasets and queries PandasAI
- `frontend/streamlit_app.py` – Streamlit UI
- `uploads/` – uploaded CSV/XLSX files
- `exports/` – generated export artifacts
- `cache/` – cache output
- `requirements.txt` – Python dependencies
- `.env` – environment file containing model and API credentials

## Features

### Backend

- CORS enabled for local development
- File validation for `.csv` and `.xlsx`
- File size limit (100 MB)
- File preview endpoint that returns row count, columns, dtypes, and sample rows
- Structured chat endpoint that normalizes PandasAI responses

### Frontend

- Upload multiple datasets in one session
- Preview uploaded files
- Delete uploaded files
- Chat with one or more selected datasets
- Render text, tables, and chart outputs in the UI
- Dark, polished interface optimized for data exploration

## Setup instructions

### 1. Prerequisites

- Python 3.10+
- `pip`
- A working LLM API key (the current setup uses Gemini via LiteLLM)

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root if it does not already exist:

```env
APIKEY=your_api_key_here
MODEL=gemini/gemini-3.1-flash-lite
```

The current project already contains a `.env` example with a Gemini model configuration.

### 5. Start the backend

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend will be available at:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs` for FastAPI Swagger UI

### 6. Start the frontend

```bash
streamlit run frontend/streamlit_app.py
```

The Streamlit app will open in your browser and use `http://localhost:8000/api` as the default backend URL.

## How to use the app

1. Open the Streamlit app.
2. Upload one or more CSV/XLSX files.
3. Use the **Preview** button to inspect dataset structure.
4. Select one or more files in the chat panel.
5. Ask a question in natural language.
6. Review the response in the interface.

## API reference

### `GET /`

Returns a basic health message.

### `POST /api/upload`

Uploads a CSV or XLSX file.

**Form-data field:** `file`

### `GET /api/files`

Returns a list of uploaded files and their file sizes.

### `DELETE /api/files/{filename}`

Deletes an uploaded file.

### `GET /api/files/{filename}/preview`

Returns the preview details for a file:

- `filename`
- `rows`
- `columns`
- `dtypes`
- `preview`

### `POST /api/chat`

Sends a chat request to PandasAI.

Request body:

```json
{
  "message": "Which department has the highest average salary?",
  "files": ["employee details 1.csv"]
}
```

Response body:

```json
{
  "type": "text",
  "content": "The Sales department has the highest average salary."
}
```

The backend may also return:

- `type: "chart"` with a chart payload or image path
- `type: "dataframe"` with a list of records

## Data flow

1. User uploads files in the Streamlit UI.
2. The frontend sends the file to the FastAPI backend.
3. The backend saves the file to `uploads/`.
4. The user selects datasets and asks a question.
5. The backend loads the files, passes them to PandasAI, and receives an AI response.
6. The backend normalizes the response.
7. The frontend renders text, tables, or charts based on the response type.

## Notes and current considerations

- `CORS` is currently configured to allow all origins for local development.
- The backend relies on a valid `APIKEY` and `MODEL` in `.env`.
- The current UI defaults to `http://localhost:8000/api`.
- A local `uploads/` directory acts as the central storage for dataset files.

## Troubleshooting

### Backend import or startup errors

- Make sure you are using the virtual environment.
- Confirm `pip install -r requirements.txt` completed successfully.
- Check that `.env` contains valid values for `APIKEY` and `MODEL`.

### Streamlit cannot connect to backend

- Ensure the FastAPI backend is running on port `8000`.
- Confirm the Streamlit app is pointing at `http://localhost:8000/api`.

### File upload issues

- Only `.csv` and `.xlsx` files are accepted.
- Large files should stay under `100 MB`.

## Development ideas

Future enhancements could include:

- Authentication and user-specific file storage
- Exporting results to CSV or Excel
- Improved chart customization
- Dashboard-style analytics views
- Saved conversation history
- Support for more file types and schema validation

## Summary

DataChat AI provides a simple, interactive way to explore datasets using natural language. It combines a FastAPI backend with a Streamlit frontend to create a practical AI-powered analytics workflow for quick insights, previews, and conversational data analysis.
