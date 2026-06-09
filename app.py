from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

from rag_service import RAGService
from onboarding_plan import OnboardingPlanGenerator
from config import APP_HOST, APP_PORT

app = FastAPI(title="Onboarding Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_service = RAGService()
plan_generator = OnboardingPlanGenerator(rag_service)


class QueryRequest(BaseModel):
    question: str
    role: Optional[str] = None
    team: Optional[str] = None


class IngestRequest(BaseModel):
    sources: list[str] = ["confluence", "jira", "gitlab", "local"]


class OnboardingPlanRequest(BaseModel):
    role: str
    team: str
    name: Optional[str] = "New Employee"


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "onboarding-agent"}


@app.post("/query")
async def query(request: QueryRequest):
    try:
        answer, sources = rag_service.query(
            question=request.question,
            role=request.role,
            team=request.team,
        )
        return {"answer": answer, "sources": sources}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
async def ingest(request: IngestRequest):
    try:
        result = rag_service.ingest(sources=request.sources)
        return {"status": "success", "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/onboarding-plan")
async def generate_onboarding_plan(request: OnboardingPlanRequest):
    try:
        plan = plan_generator.generate(
            role=request.role,
            team=request.team,
            name=request.name,
        )
        return {"plan": plan}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/collections/stats")
def collection_stats():
    try:
        stats = rag_service.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("app:app", host=APP_HOST, port=APP_PORT, reload=True)
