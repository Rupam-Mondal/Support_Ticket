from pathlib import Path

from fastapi import FastAPI, Form, HTTPException
from src.Services.Index_Phase.index_pipeline import index_phase
from src.Services.Retrieve_Phase.ask_question import llm_response


app = FastAPI(title="Enterprise IT Helpdesk Assistant", version="0.2.0")

@app.get("/ping")
def ping_check():
    return {
        "message":"This is for backend check"
    }

KNOWLEDGE_BASE_PATH = Path(__file__).resolve().parents[1] / "data" / "helpdesk_knowledge_base.md"


@app.post("/index_documents") 
async def indexing():     
    try:
        result = await index_phase(str(KNOWLEDGE_BASE_PATH))
        return {
            "message":"Indexed successfully",
            **result
        }
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))

@app.post("/ask_question")
async def ask_query(
    query: str = Form(...),
    user_id: str = Form(...),
    role: str = Form(...),
):
    try:
        role = role.strip().lower()
        user_id = user_id.strip()
        if role not in {"user", "admin"}:
            raise ValueError("Role must be either 'user' or 'admin'.")
        if not user_id:
            raise ValueError("user_id cannot be empty.")

        response = await llm_response(query, user_id, role)
        return {
            "message":"Answered successfully",
            "data": response["answer"],
        }
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))
