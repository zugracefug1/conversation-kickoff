# =============================================================================
# 회화 킥오프 - 3년 과정 자료 읽기 (course.py)
# 버전: v1.4.0 (2026-12-19)
#
# 이 파일에 있는 것
#   - curriculum/syllabus.json: 6단계 × 26주 주제
#   - curriculum/{lang}/s{단계}_{1|2}.json: 주마다 5장면의 여러 번 주고받는 대화
#     (ja·es·zh·en 모두 1~6단계 전체 자료가 들어 있어요)
#   - 장면 번호(0~779)로 단계·주·장면을 찾고, 승급 시험 문제를 뽑아요.
#
# 변경 이력
#   v1.4.0 (2026-12-19) 코드 변경 없음. 4개 언어 4~6단계 자료가 들어가 전체 6단계 완성
#   v1.3.0 (2026-12-19) 첫 버전
# =============================================================================

import json
import os
import random

import streamlit as st

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "curriculum")
SCENES_PER_WEEK = 5
WEEKS_PER_STAGE = 26
PER_STAGE = SCENES_PER_WEEK * WEEKS_PER_STAGE  # 130
STAGES = 6
TOTAL = PER_STAGE * STAGES  # 780

LEVELS = {
    "ja": ["A1", "A1+", "A2", "A2+", "B1", "B1"],
    "zh": ["A1", "A1+", "A2", "A2+", "B1", "B1"],
    "es": ["A1", "A2", "A2+", "B1", "B1+", "B2"],
    "en": ["A1", "A2", "A2+", "B1", "B1+", "B2"],
}
STAGE_CAN = [
    "인사, 매점, 경기 중 콜",
    "학교 생활, 좋아하는 선수 소개",
    "해외 축구 직관 여행",
    "고등학교 생활, 내 생각 말하기",
    "대학 생활, 전화·예약 처리",
    "대학 발표, 중계 알아듣기",
]
STAGE_WHEN = ["0~6개월", "6~12개월", "1년~1년 반", "1년 반~2년", "2년~2년 반", "2년 반~3년"]


@st.cache_data(show_spinner=False)
def syllabus():
    with open(os.path.join(BASE, "syllabus.json"), encoding="utf-8") as f:
        return json.load(f)["stages"]


@st.cache_data(show_spinner=False)
def stage_weeks(lang, stage):
    """한 단계의 26주 자료. 아직 없는 파일은 빈 주로 채워요."""
    weeks = []
    for part in (1, 2):
        path = os.path.join(BASE, lang, f"s{stage}_{part}.json")
        if os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    weeks += json.load(f).get("weeks", [])
            except Exception:
                pass
    weeks = sorted(weeks, key=lambda w: w.get("w", 0))
    return weeks


def locate(idx):
    """장면 번호 → (단계 1~6, 주 1~26, 장면 0~4)"""
    stage = idx // PER_STAGE + 1
    rest = idx % PER_STAGE
    return stage, rest // SCENES_PER_WEEK + 1, rest % SCENES_PER_WEEK


def scene(lang, idx):
    stage, week, k = locate(idx)
    weeks = stage_weeks(lang, stage)
    for w in weeks:
        if w.get("w") == week:
            sc = w.get("scenes", [])
            if k < len(sc):
                return w.get("theme", ""), sc[k]
    return None, None


def available(lang, stage):
    return sum(len(w.get("scenes", [])) for w in stage_weeks(lang, stage))


def exam_questions(lang, stage, n=10, seed=0):
    """승급 시험: 그 단계의 me 턴에서 n개를 뽑아요. (바로 앞 상대 말, 정답, 오답들)"""
    pool = []
    for w in stage_weeks(lang, stage):
        for sc in w.get("scenes", []):
            prev = None
            for t in sc.get("turns", []):
                if t.get("s") == "me" and t.get("x"):
                    pool.append((sc.get("sit", ""), prev, t))
                prev = t
    rng = random.Random(f"exam-{lang}-{stage}-{seed}")
    rng.shuffle(pool)
    return pool[:n]
