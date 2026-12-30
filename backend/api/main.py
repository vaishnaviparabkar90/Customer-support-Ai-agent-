
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from uuid import uuid4

# Import our existing LangGraph agent
from backend.agent.graph import invoke_agent


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="E-commerce Customer Support AI Agent",
    description="AI-powered customer support system",
    version="1.0.0"
)


# ==================================================
# CORS CONFIGURATION
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# REQUEST AND RESPONSE SCHEMAS
# ==================================================

class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    thread_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    thread_id: str


# ==================================================
# API ROUTES
# ==================================================

@app.get("/")
def home():

    return {
        "message": "Customer Support AI Agent API is running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# ==================================================
# CHAT ENDPOINT
# ==================================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:

        # Use existing thread ID or create a new one
        thread_id = request.thread_id or str(uuid4())

        # Invoke our LangGraph agent
        agent_response = invoke_agent(
            user_message=request.message,
            thread_id=thread_id
        )

        return ChatResponse(
            response=agent_response,
            thread_id=thread_id
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your message."
        )
