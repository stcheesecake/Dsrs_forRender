import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from tqdm import tqdm

from services.recommend_service import kakao_category_search_cached
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "장애인스포츠강좌이용권시설정보.csv")
DATA_PATH = os.path.abspath(DATA_PATH)

df = pd.read_csv(DATA_PATH, encoding="utf-8")

features = []

tqdm.write("📌 각 시설 주변 POI 수집 시작... (카카오 API + 캐시 활용)")

# tqdm로 진행률 표시 (print 대신 tqdm.write 사용)
for i, row in tqdm(df.iterrows(), total=len(df), desc="POI 수집 진행률"):
    lat = row["FCLTY_CRDNT_LA"]
    lng = row["FCLTY_CRDNT_LO"]

    bus      = kakao_category_search_cached(lat, lng, "BS3", "bus")
    subway   = kakao_category_search_cached(lat, lng, "SW8", "subway")
    hospital = kakao_category_search_cached(lat, lng, "HP8", "hospital")
    pharmacy = kakao_category_search_cached(lat, lng, "PM9", "pharmacy")

    features.append([
        len(bus),
        len(subway),
        len(hospital),
        len(pharmacy)
    ])

tqdm.write("📌 PCA 환경 점수 계산 중...")


# PCA
X = np.array(features)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

pca = PCA(n_components=1)
env_scores = pca.fit_transform(X_scaled).flatten()

df["env_score"] = env_scores

OUTPUT_PATH = os.path.join(BASE_DIR, "..", "data", "장애인스포츠강좌이용권시설정보_env.csv")
OUTPUT_PATH = os.path.abspath(OUTPUT_PATH)

df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

tqdm.write(f"🎉 환경 점수 CSV 생성 완료 → {OUTPUT_PATH}")
