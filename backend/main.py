import sys
import os
from fastapi import FastAPI
from models.schemas import RecommendRequest, FacilityResponse
from services.data_loader import load_facilities
from services.recommend_service import recommend_facilities
from fastapi.middleware.cors import CORSMiddleware
from services.chatbot import run_dialog, extract_backend_payload
from pydantic import BaseModel
class ChatRequest(BaseModel):
    user_id: str
    message: str
    max_distance_km: float | None = None
    current_address: str | None = None

class ChatResponse(BaseModel):
    reply: str
    backend_payload: dict | None = None


app = FastAPI()

# ★ 프론트엔드에서 호출 허용 (개발용이니까 전체 * 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # 나중에 필요하면 특정 도메인으로 좁혀도 됨
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    reply, payload = run_dialog(
        req.user_id,
        req.message,
        req.max_distance_km,
        req.current_address
    )

    return ChatResponse(
        reply=reply,
        backend_payload=payload
    )

@app.post("/recommend", response_model=list[FacilityResponse])
def recommend(req: RecommendRequest):
    df = load_facilities()

    results = recommend_facilities(
        df=df,
        user_lat=req.user_lat,
        user_lng=req.user_lng,
        sport=req.sport,
        max_distance_km=req.max_distance_km
    )

    return results
