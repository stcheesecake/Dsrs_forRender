# ---- Python 3.10 기반 이미지 ----
FROM python:3.10-slim

# ---- 작업 디렉토리 설정 ----
WORKDIR /app

# ---- 시스템 패키지 설치 (pip 빌드에 필요한 최소 패키지) ----
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# ---- requirements.txt 복사 및 설치 ----
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# ---- 전체 코드 복사 ----
COPY . /app

# ---- uvicorn 실행 ----
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]