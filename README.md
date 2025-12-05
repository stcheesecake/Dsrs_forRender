# 1. 서비스명
### 장애인 및 취약계층 대상 체육시설 추천 및 안내 서비스
<br>
<br>

# 2. 서비스 상세 내용
## 2.1 첫 화면 - AI 챗봇 인터페이스
- 음성(TTS) / 키보드 입력 모두 지원
- 사용자가 자연어로 **현재 몸 상태, 운동 목적, 하고 싶은 운동 느낌(추상적 표현 포함)** 등을 입력
  - EX. "현재 무릎이 안 좋아서 멀리는 못가. 현재 내 상태에서 가볍게 할 운동 종목 추천해줘."

## 2.2 LLM(GPT API) 기반 운동 종목 추천
- 사용자의 자연어 입력을 GPT가 해석
- 내부 데이터셋의 목록과 매핑(데이터셋 내 MAIN_ITEM_NM 컬럼)
- 사용자 상태 + 희망 운동을 고려한 종목 추천

## 2.3 사용자 선택 기반 최종 운동 확정
- 사용자가 추천된 운동 중 하나 선택
    - “이 운동 괜찮다”
    - “이 종목으로 할래요”
- 혹은 추가 질문
  - 네가 봤을 땐 이 중에 어떤게 나은거 같아?

## 2.4 시설 추천 (Rule-based Ranking)
- 사용자가 선택한 종목을 제공하는 시설 필터링 후 점수 기반 랭킹 : 
  - 거리 점수 : 가까울수록 비선형 증가
  - 접근성 점수 : 지하철 / 버스 등 대중교통 접근성 점수
  - 위급 상황 대비 인접 의료시설 점수 : 의료 시설 등이 근처에 있을 경우 추가 가중치 점수
- 총점 기준 top-k(k = 5) 시설 추천

<br>
<br>

# 3. 디렉토리 구조
Disabled_sports_recommend/
<br>
├─ backend/ 
<br>
│   ├─ main.py
<br>
│   ├─ data/
<br>
│   │   └─ 장애인스포츠강좌이용권시설정보.csv
<br>
│   ├─ services/
<br>
│   │   ├─ data_loader.py
<br>
│   │   └─ recommend_service.py
<br>
│   ├─ models/
<br>
│   │   └─ schemas.py
<br>
│   └─ requirements.txt
<br>
├─ frontend/
<br>
│   └─ test.html   ← 지도 데모
<br>
├─ chatbot/
<br>
├─ docs/
<br>
│   └─ api_spec.md   ← API 명세서
<br>
└─ reference/