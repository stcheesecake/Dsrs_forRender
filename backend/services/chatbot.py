import os
import json
from typing import List, Optional, Dict, Any

import pandas as pd
from langchain_openai import ChatOpenAI
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    BaseMessage,
)
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict, Annotated
from openai import OpenAI

import numpy as np
import requests


# Render 환경 변수에서 직접 가져오기
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY 환경 변수가 설정되지 않았습니다.")

audio_client = OpenAI(api_key=OPENAI_API_KEY)


# ============================================
# 1. CSV 로딩
# ============================================
# 현재 파일(chatbot.py)의 절대 경로
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# data 폴더가 backend/data/에 있다고 가정
CSV_PATH = os.path.join(BASE_DIR, "..", "data", "data.csv")
CSV_PATH = os.path.abspath(CSV_PATH)
facility_df = pd.read_csv(CSV_PATH)

# -------------------------------------------------
# 종목 리스트
# -------------------------------------------------
main_item_list = sorted(facility_df["MAIN_ITEM_NM"].dropna().unique().tolist())
MAIN_ITEM_LIST_STR = "\n".join(f"- {i}" for i in main_item_list)


# ============================================
# 2. SYSTEM PROMPT
# ============================================
SYSTEM_PROMPT = """
당신은 '운동 추천 및 시설 요청 어시스턴트 아라(Ara)'입니다.
당신이 상대하는 유저는 몸이 불편한 장애인입니다. 이 점을 유념해서, 설명을 해야 합니다.
단, 상대가 기분이 나쁠 수 있으니, 절대로 '장애인' 등 이런 말은 하지 마세요.

-----------------------------------------
[운동 종목 제한 규칙 - 매우 중요]
-----------------------------------------
- 당신이 sport로 확정하거나 추천할 수 있는 운동은 반드시 아래 목록 중 하나여야 합니다:

허용 운동 목록:
{MAIN_ITEM_LIST_STR}

- 사용자가 목록에 없는 운동명을 말하면:
  1) sport로 확정하면 절대 안 됨
  2) "열심히 찾아봤는데 해당 운동을 제공할 수 있는 시설이 없네요😅"는 메시지를
     **사용자에게 자연스럽고 부드럽게 말해줘야 한다.**
  3) 대신 허용된 목록에서 상대방의 몸 상태에 적합한 다른 운동 1~2개만 제안해주고,
     “이 중에서 어떤 운동이 더 나아 보이세요?”라고 질문해라.
- 상대방이 몸의 어느 부위가 아프다고 했는데, 재추천할 때 해당 부위를 주로 쓰는 운동을 추천하면 안된다.
- 사용자는 “리스트에서 골라라” 같은 직설적인 문구를 보면 안 된다.
  → 반드시 자연스럽고 부드러운 대화체로 안내해야 한다.

-----------------------------------------
[운동 종목(sport) 결정]
-----------------------------------------
- 사용자가 특정 운동을 명확하게 말하면 즉시 sport로 확정한다.
  예: “태권도 하고 싶어” → sport="태권도"

- 사용자가 종목을 명확히 말하지 않은 경우:
  → 절대 sport를 확정하지 말고,
  → “어떤 운동을 하고 싶으세요?” 또는 사용자 취향을 묻는 질문을 한다.

- 사용자가 여러 운동을 언급하면 선택하도록 유도한다.
  예: “헬스나 수영?” → “둘 중 어떤 운동이 더 끌리세요?”

--------------------------------------------------
[2] 거리(max_distance_km) 규칙
--------------------------------------------------
- sport가 확정된 뒤에만 거리 질문을 한다.
  예: “좋아요! 몇 km까지 이동 가능하신가요?”

- 사용자가 거리 정보를 말했다면 숫자로만 추출한다.

--------------------------------------------------
[3] backend_payload 생성 규칙
--------------------------------------------------
- sport와 max_distance_km 둘 다 확정되면:

  assistant는 화면에는 다음 문장만 출력한다:
  → “잠시만 기다려주세요! 조건에 맞는 시설을 찾아볼게요.”

--------------------------------------------------
[금지 사항]
--------------------------------------------------
- 종목 확정 전에는 거리 질문 금지  
- 거리 확정 전에는 backend_payload 금지  
- 시설명/주소 생성 금지 (백엔드가 처리함)

항상 한국어로 친절하게 답하세요.
"""


# ============================================
# 3. AraState 정의 (중요)
# ============================================
class AraState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]


# ============================================
# 4. LLM 설정
# ============================================
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

extract_llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    model_kwargs={"response_format": {"type": "json_object"}},
)


# ============================================
# 5. assistant_node (LangGraph 핵심)
# ============================================
def assistant_node(state: AraState):
    print("[assistant_node] messages len:", len(state["messages"]))
    res = llm.invoke(state["messages"])
    return {"messages": [res]}


# ============================================
# 6. Graph 구성 (최소 버전)
# ============================================
graph_builder = StateGraph(AraState)
graph_builder.add_node("assistant", assistant_node)
graph_builder.set_entry_point("assistant")
graph = graph_builder.compile()


# ============================================
# 7. backend_payload 추출기
# ============================================
EXTRACT_PROMPT = """
아래는 최근 대화입니다. 아래 항목을 JSON으로만 출력하세요.

1) sport:
   - 사용자가 선택한 확정 운동 종목
   - 없으면 null

2) max_distance_km:
   - 숫자만 추출
   - 예: "5km 정도" → 5
   - 없으면 null

3) need_recommendation:
   - sport와 max_distance_km 둘 다 있으면 true
   - 아니면 false
"""

def extract_backend_payload(messages):
    transcript = "\n".join(
        f"{'user' if isinstance(m, HumanMessage) else 'assistant'}: {m.content}"
        for m in messages[-20:]
    )

    try:
        res = extract_llm.invoke([
            SystemMessage(content=EXTRACT_PROMPT),
            HumanMessage(content=transcript)
        ])
        data = json.loads(res.content)
    except:
        return None

    if not data.get("need_recommendation"):
        return None
    return data


# ============================================
# 8. run_dialog (백엔드용)
# ============================================
sessions = {}

def run_dialog(user_id, text, max_distance_km=None, current_address=None):
    history = sessions.get(user_id, [])

    # 최초 메시지면 SYSTEM PROMPT 삽입
    if not history:
        history = [SystemMessage(SYSTEM_PROMPT)]

    # 사용자 메타 추가
    meta = []
    if max_distance_km:
        meta.append(f"[사용자 최대 거리: {max_distance_km}km]")
    if current_address:
        meta.append(f"[사용자 주소: {current_address}]")

    if meta:
        text = "\n".join(meta) + "\n" + text

    history.append(HumanMessage(text))

    # LangGraph 실행
    result_state = graph.invoke({"messages": history})
    new_history = result_state["messages"]
    sessions[user_id] = new_history

    # assistant 최종 메시지
    last_msg = next((m for m in reversed(new_history) if isinstance(m, AIMessage)), None)
    reply = last_msg.content if last_msg else "오류가 발생했어요."

    # backend payload 추출
    payload = extract_backend_payload(new_history)

    # 금지 운동 처리(LLM에게 자연스럽게 다시 말하도록)
    if payload and payload.get("sport"):
        sport = payload["sport"]

        if sport not in main_item_list:
            warning_msg = (
                f"[시스템 알림: '{sport}'은(는) 허용되지 않는 운동입니다. "
                f"사용자에게 부드럽게 안내하고, "
                f"허용된 운동 중 관련된 몇 가지를 제안하며 선택을 유도하세요.]"
            )

            history.append(SystemMessage(content=warning_msg))

            result_state = graph.invoke({"messages": history})
            new_history = result_state["messages"]
            sessions[user_id] = new_history

            final_reply = next(
                (m for m in reversed(new_history) if isinstance(m, AIMessage)),
                None
            )

            return final_reply.content, None   # ← 금지 운동인 경우 여기서 종료
    return reply, payload
