import math
import os
import json
import requests
from pathlib import Path

KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")

if not KAKAO_REST_API_KEY:
    raise ValueError("KAKAO_REST_API_KEY 환경 변수가 설정되지 않았습니다.")

# 캐시 폴더 생성
BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)


# -----------------------------------
# (1) 거리 계산 (Haversine)
# -----------------------------------
def haversine(lat1, lng1, lat2, lng2):
    R = 6371  # km
    dLat = math.radians(lat2 - lat1)
    dLng = math.radians(lng2 - lng1)

    a = (math.sin(dLat / 2)**2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(dLng / 2)**2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c


# -----------------------------------
# (2) 캐싱 기능
# -----------------------------------
def cache_file(category, lat, lng):
    lat_r = f"{lat:.4f}"   # 소수점 4자리 → 약 11m 단위
    lng_r = f"{lng:.4f}"
    folder = CACHE_DIR / category
    folder.mkdir(exist_ok=True)
    return folder / f"{lat_r}_{lng_r}.json"


def load_cache_if_close(category, lat, lng, max_diff_km=0.1):
    folder = CACHE_DIR / category
    if not folder.exists():
        return None

    for f in folder.glob("*.json"):
        try:
            lat_key, lng_key = f.stem.split("_")
            cached_lat = float(lat_key)
            cached_lng = float(lng_key)

            if haversine(lat, lng, cached_lat, cached_lng) <= max_diff_km:
                with open(f, "r", encoding="utf-8") as cf:
                    return json.load(cf)
        except:
            continue

    return None


# -----------------------------------
# (3) Kakao REST API + 캐싱
# -----------------------------------
def kakao_category_search_cached(lat, lng, code, category, radius=700):
    # 1) 캐시 우선 확인
    cached = load_cache_if_close(category, lat, lng)
    if cached is not None:
        return cached

    # 2) 실제 API 호출
    url = "https://dapi.kakao.com/v2/local/search/category.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    params = {
        "category_group_code": code,
        "y": lat,
        "x": lng,
        "radius": radius,
        "size": 15,
    }
    res = requests.get(url, headers=headers, params=params).json()
    docs = res.get("documents", [])

    results = [
        {
            "name": d["place_name"],
            "lat": float(d["y"]),
            "lng": float(d["x"])
        }
        for d in docs
    ]

    # 3) 캐시 저장
    fpath = cache_file(category, lat, lng)
    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    return results


# -----------------------------------
# (4) 비선형 거리 점수
# -----------------------------------
def distance_score(distance_km, alpha=1.1):
    return math.exp(-alpha * distance_km)


# -----------------------------------
# (5) 접근성 점수 계산
# -----------------------------------
def compute_accessibility_score(fac_lat, fac_lng, user_has_subway, user_has_bus):
    # 시설 주변 검색 (캐싱 사용)
    subway_list   = kakao_category_search_cached(fac_lat, fac_lng, "SW8", "subway")
    bus_list      = kakao_category_search_cached(fac_lat, fac_lng, "BS3", "bus")
    hospital_list = kakao_category_search_cached(fac_lat, fac_lng, "HP8", "hospital")
    pharmacy_list = kakao_category_search_cached(fac_lat, fac_lng, "PM9", "pharmacy")

    def score_sum(points, weight):
        s = 0
        for p in points:
            d = haversine(fac_lat, fac_lng, p["lat"], p["lng"])
            s += weight / (1 + d)  # 가까울수록 크게 반영
        return s

    W_SUBWAY = 1.0
    W_BUS = 0.7
    W_HOSPITAL = 0.5
    W_PHARMACY = 0.3

    subway_score = score_sum(subway_list, W_SUBWAY) if user_has_subway else 0
    bus_score = score_sum(bus_list, W_BUS) if user_has_bus else 0
    hospital_score = score_sum(hospital_list, W_HOSPITAL)
    pharmacy_score = score_sum(pharmacy_list, W_PHARMACY)

    return subway_score, bus_score, hospital_score, pharmacy_score


# -----------------------------------
# (6) 최종 추천 엔진
# -----------------------------------
def normalize_sport_name(name: str) -> str:
    return name.strip()

def recommend_facilities(df, user_lat, user_lng, sport, max_distance_km, top_k=5):

    # 사용자 주변 접근성 판단
    user_has_subway = len(
        kakao_category_search_cached(user_lat, user_lng, "SW8", "user_subway", radius=1200)
    ) > 0

    user_has_bus = len(
        kakao_category_search_cached(user_lat, user_lng, "BS3", "user_bus", radius=800)
    ) > 0

    # 종목 필터
    sport = normalize_sport_name(sport)   # 1) 정확 일치 우선
    sub = df[df["sport"] == sport]        # 2) 부정확한 공백 등 흔한 패턴 문제 대비
    if len(sub) == 0:
        sub = df[df["sport"].str.contains(sport, case=False, na=False)]

    results = []

    # 가중치
    W_DISTANCE = 0.55
    W_SUBWAY   = 0.20
    W_BUS      = 0.12
    W_HOSPITAL = 0.08
    W_PHARMACY = 0.05
    W_ENV = 0.25
    for _, row in sub.iterrows():
        fac_lat, fac_lng = row["lat"], row["lng"]
        env_score = row.get("env_score", 0)
        d = haversine(user_lat, user_lng, fac_lat, fac_lng)
        if d > max_distance_km:
            continue

        dist_score = distance_score(d)

        subway_score, bus_score, hospital_score, pharmacy_score = compute_accessibility_score(
            fac_lat, fac_lng, user_has_subway, user_has_bus
        )

        final_score = (
            dist_score * W_DISTANCE +
            subway_score * W_SUBWAY +
            bus_score * W_BUS +
            hospital_score * W_HOSPITAL +
            pharmacy_score * W_PHARMACY +
            env_score * W_ENV
        )

        results.append({
            "name": row["name"],
            "address": row["address"],
            "address_detail": row["address_detail"],
            "sport": row["sport"],
            "lat": fac_lat,
            "lng": fac_lng,
            "distance_km": round(d, 3),
            "final_score": round(final_score, 4),
        })

    results.sort(key=lambda x: x["final_score"], reverse=True)
    return results[:top_k]
