import pandas as pd

# =============== 🔥 출력 옵션 설정 (축약 방지) ===============
pd.set_option('display.max_columns', None)     # 모든 컬럼 표시
pd.set_option('display.max_colwidth', None)    # 컬럼 축약(...) 없이 표시
pd.set_option('display.width', 1000)           # 화면 폭 넓게
# ============================================================

# CSV 불러오기
df = pd.read_csv("장애인스포츠강좌이용권시설정보.csv")

# 컬럼명 확인
print("Columns:", df.columns.tolist())

# sport 또는 MAIN_ITEM_NM 중 어느 컬럼이 있는지 확인
target_col = None
for col in ["sport", "MAIN_ITEM_NM", "main_item_nm", "종목", "주종목명"]:
    if col in df.columns:
        target_col = col
        break

if target_col is None:
    raise ValueError("운동 종목 컬럼(sport, MAIN_ITEM_NM 등)을 찾을 수 없습니다.")


# ====================================================
# ⭐ MAIN_ITEM_NM 종류 출력 (중복 제거)
# ====================================================
print("\n===============================")
print(f"📌 '{target_col}' 컬럼의 종목 종류(중복 제거)")
print("===============================")

unique_items = df[target_col].dropna().unique()

for item in unique_items:
    print(" -", item)

print(f"\n총 {len(unique_items)}개 종목이 존재합니다.")


# ====================================================
# 🔍 FCLTY_NM + FCLTY_ADDR + MAIN_ITEM_NM 기준 중복 탐색
# ====================================================
required_cols = ["FCLTY_NM", "FCLTY_ADDR", target_col,
                 "FCLTY_DETAIL_ADDR", "FCLTY_CRDNT_LO", "FCLTY_CRDNT_LA"]

for c in required_cols:
    if c not in df.columns:
        raise ValueError(f"⚠️ '{c}' 컬럼이 CSV에 존재하지 않습니다.")

print("\n\n===============================")
print("📌 FCLTY_NM + FCLTY_ADDR + MAIN_ITEM_NM 중복 시설 확인 (요약 컬럼만, 축약 없이 출력)")
print("===============================")

# 1) 세 개 컬럼 기준 그룹핑
dup_groups = df.groupby(["FCLTY_NM", "FCLTY_ADDR", target_col]).size()

# 2) 2개 이상 겹치는 경우만
dup_groups = dup_groups[dup_groups >= 2]

# 3) 출력 컬럼 매핑
output_cols = {
    "FCLTY_NM": "name",
    "FCLTY_ADDR": "address",
    "FCLTY_DETAIL_ADDR": "address_detail",
    target_col: "sport",
    "FCLTY_CRDNT_LO": "lng",
    "FCLTY_CRDNT_LA": "lat"
}

if len(dup_groups) == 0:
    print("중복된 시설명 + 주소 + 종목 조합이 없습니다.")
else:
    for (name, addr, item), count in dup_groups.items():
        print(f"\n🔸 '{name}' | '{addr}' | '{item}' → {count}개 중복됨")

        rows = df[
            (df["FCLTY_NM"] == name) &
            (df["FCLTY_ADDR"] == addr) &
            (df[target_col] == item)
        ]

        reduced_rows = rows[list(output_cols.keys())].rename(columns=output_cols)

        print(reduced_rows)
