from pydantic import BaseModel

# -----------------------------------
# 요청(Request) 스키마
# -----------------------------------
class RecommendRequest(BaseModel):
    user_lat: float
    user_lng: float
    sport: str
    max_distance_km: float = 5.0   # 사용자가 설정한 최대 거리


# -----------------------------------
# 응답(Response) 스키마
# -----------------------------------
class FacilityResponse(BaseModel):
    name: str
    address: str
    address_detail: str | None = None
    sport: str
    lat: float
    lng: float
    distance_km: float
    final_score: float
