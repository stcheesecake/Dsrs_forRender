from plistlib import loads

# CSV 원본 데이터를 벡엔드단에서 쓰기 편한 깨끗한 테이블로 만들어서 넘겨주기 위함
# load_facilities() :
#     - 장애인스포츠강좌이용권시설정보.csv 를 읽고,
#     - 실제로 쓸 6개 컬럼만 골라서 전처리 후, df로 변환
# 나중에 추천 알고리즘 / api에서 이 함수 호출,
# df = load_facilities를 통해 바로 쓰면 되는 정리된 시설 데이터를 얻기 위함


import pandas as pd
import os

def load_facilities():
    # 현재 파일(data_loader.py)의 절대경로 기준
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    # backend/data/data.csv 경로 구성
    CSV_PATH = os.path.join(BASE_DIR, "..", "data", "data.csv")
    CSV_PATH = os.path.abspath(CSV_PATH)

    # CSV 로드
    df = pd.read_csv(CSV_PATH, encoding="utf-8")

    # 필요한 컬럼만 rename
    rename_map = {
        "FCLTY_NM": "name",
        "FCLTY_ADDR": "address",
        "FCLTY_DETAIL_ADDR": "address_detail",
        "MAIN_ITEM_NM": "sport",
        "FCLTY_CRDNT_LO": "lng",
        "FCLTY_CRDNT_LA": "lat"
    }
    df = df.rename(columns=rename_map)

    # 필요한 6개 컬럼만 남기기
    df = df[list(rename_map.values())]

    # 좌표 없는 시설 제거
    df = df.dropna(subset=["lat", "lng"])
    df["lat"] = df["lat"].astype(float)
    df["lng"] = df["lng"].astype(float)

    return df
