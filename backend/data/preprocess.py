import pandas as pd

# ===== CSV 로드 =====
df = pd.read_csv("장애인스포츠강좌이용권시설정보_env.csv")

# MAIN_ITEM_NM 컬럼 자동 탐색
target_col = None
for col in ["MAIN_ITEM_NM", "sport", "main_item_nm", "종목", "주종목명"]:
    if col in df.columns:
        target_col = col
        break

if target_col is None:
    raise ValueError("MAIN_ITEM_NM(또는 종목 컬럼)을 찾을 수 없습니다.")

# ===== 중복 그룹 기준 =====
group_cols = ["FCLTY_NM", "FCLTY_ADDR", target_col]

# 원본 인덱스 유지
df["_orig_idx"] = df.index

# 최종적으로 선택된 행 저장 리스트
selected_rows = []

for _, group in df.groupby(group_cols):
    # 각 row의 결측치 개수 계산
    group["na_count"] = group.isna().sum(axis=1)

    # 1) 결측치 없는 행 찾기
    no_na_rows = group[group["na_count"] == 0]

    if len(no_na_rows) == 1:
        # 결측치 없는 행이 정확히 1개 → 이것만 선택
        chosen = no_na_rows
    else:
        # 결측치 없는 행이 없거나, 2개 이상이면 → 인덱스 가장 작은 행 선택
        chosen = group.loc[group["_orig_idx"].idxmin()].to_frame().T

    selected_rows.append(chosen)

# ===== 선택된 행 병합 =====
clean_df = pd.concat(selected_rows, ignore_index=True)

# 불필요한 임시 컬럼 제거
clean_df = clean_df.drop(columns=["_orig_idx", "na_count"])

# ===== 최종 저장 =====
clean_df.to_csv("data.csv", index=False)

print("✅ 중복 제거 완료 → data.csv 저장됨")
print("👉 최종 행 개수:", len(clean_df))
