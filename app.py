# =============================================================================
# 회화 킥오프 (Conversation Kickoff) - app.py
# 버전: v1.4.0 (2026-12-19)
#
# 무엇을 하는 앱인가
#   일상과 축구 경기 상황에서 실제로 쓰는 일본어·스페인어·중국어·영어를 "경기"처럼
#   대화로 배우는 휴대폰용 Streamlit 앱이에요.
#
# 현재 기능
#   0) 사용자 고르기 (storage.py)
#      - 앱을 열면 누가 공부할지 고르고, 최대 6명까지 사람마다 언어·진도·XP·연속 출석·카드를 따로 관리
#      - 사용자 추가, 이름 바꾸기, 지우기(동의 체크 후)
#   1-A) 3년 과정 (course.py, curriculum/)
#      - 6단계 × 26주 × 주 5장면 = 언어마다 780장면의 여러 번 주고받는 대화
#        (4개 언어 모두 1~6단계 전체 자료가 들어 있어요. 4개 언어 합계 3,120장면)
#        유스팀(중학교) → 2군 → 1군 데뷔(해외 축구 직관 여행) → 주전(고등학교) → 주장(대학 입학) → 해외 리그(대학 생활)
#      - 로드맵: 지금 단계·주차, 전체 진도, 단계별 목표 수준(일·중 B1, 영·스 B2)
#      - 긴 대화: 상대 말 듣기 → 이어지는 내 대답 고르기 → 말로 따라 하기(발음 비교)
#      - 단계 끝 승급 시험(10문제 중 7개 이상 통과해야 다음 단계)
#      - 지난 주제 골라 다시 하기
#   1-B) 킥오프 연습(예전 홈): 시즌 3라운드 경기 모드
#   1) 홈
#      - 배울 언어 고르기: 일본어 / 스페인어 / 중국어 / 영어 (제목 바로 아래, 화면 너비만큼 큰 버튼)
#      - 경기장 고르기: 축구 경기 / 일상 회화
#      - 시즌 모드: 상황마다 3라운드. 이기면 다음 라운드가 열려요.
#      - 오늘의 미션: 한 경기에서 3연속 콤보 만들기 (+30 XP, 하루 한 번)
#      - 난이도 조절: 원어민 말 속도(0.7x / 1.0x / 1.2x),
#        글자 도움(한글 발음 / 로마자·병음·뜻만 / 원문만), 대답 제한 시간(10 / 6 / 4초)
#      - 레벨, XP, 연속 출석일 표시
#   2) 경기(대화 연습)
#      - 점수판: 정답이면 골, 오답이면 실점, 늦으면 슛이 막혀요.
#      - 콤보: 3연속부터 XP 2배
#      - 제한 시간 막대: 장면이 뜬 순간부터 남은 시간을 보여 줘요.
#      - 원어민 음성 듣기: Google 음성(gTTS)을 고른 속도로 재생
#      - 3지선다로 대답 고르기 (오답 보기는 같은 상황의 다른 표현에서 자동 선택)
#      - 현지 발음 한글 표기: 중국어는 성조 화살표(→ ↗ ↘↗ ↘ ·)와 한글·병음 칩,
#        스페인어·영어는 강세 글자를 크게, 일본어는 약해지는 소리를 흐리게 (voice.py)
#      - 내 발음 비교(따라 말하기): 녹음하면 원어민 음성과 비교해
#        닮은 정도(%)와 소리·높낮이·빠르기 점수, 높낮이 그래프(원어민 실선, 나 점선),
#        음절·단어별 피드백("끝을 더 올려요" 등)을 보여 줘요.
#        원어민 듣기 / 내 녹음 / 번갈아 듣기. 80% 이상이면 슈팅 성공 +5 XP.
#   3) 결과
#      - 경기 결과, 정답 수, 슈팅 파워 평균, 얻은 XP
#      - 표현 카드 팩 열기 (일반 / 레어 / 전설)
#      - 다시 연습할 말 목록, 틀린 것만 다시, 다음 라운드
#   4) 표현 카드 도감
#      - 모은 카드와 잠긴 카드 보기, 카드 골라 현지 발음 보기·듣기·내 발음 비교
#
# 진행 저장 방식
#   사용자별 진도를 진도 전용 GitHub 저장소의 profiles.json에 저장해요 (storage.py).
#   Streamlit 비밀 설정 [github] token, repo 가 필요해요. 없으면 화면을 연 동안만 기억해요.
#
# 필요한 것
#   requirements.txt: streamlit, gTTS, pykakasi, pypinyin, SpeechRecognition, numpy, soundfile, requests
#   음성 합성·인식은 인터넷(Google)이 필요해요.
#
# 변경 이력
#   v1.4.0 (2026-12-19) 3년 과정 4·5·6단계 대화 자료 추가로 4개 언어 모두 6단계까지 완성
#                       (주전·주장·해외 리그: 고등학교·대학 생활, 배틀그라운드, 해외 축구 직관·중계 듣기).
#                       단계마다 대화 길이가 늘어나요(6단계는 장면마다 6번 주고받기).
#   v1.3.0 (2026-12-19) 3년 과정(로드맵·긴 대화·승급 시험)과 4개 언어 대화 자료 추가,
#                       사용자 고르기와 사용자별 진도 저장(GitHub) 추가. 주소창 저장은 사용하지 않음.
#                       홈에 '3년 과정 / 킥오프 연습' 전환 추가.
#   v1.2.0 (2026-12-19) 내 발음 비교 기능(닮은 정도, 소리·높낮이·빠르기, 높낮이 그래프,
#                       음절별 피드백, 번갈아 듣기)과 현지 발음 한글 표기(중국어 성조 화살표,
#                       강세·약한 소리 표시) 추가. 영어 추가(축구·일상 각 12장면).
#                       카드 도감에서도 발음 연습 가능. 확인받은 시안 5·6번 화면 반영.
#   v1.1.0 (2026-12-19) 중국어 추가: 축구·일상 각 12장면, 글자 도움 한글 발음/병음/한자만,
#                       중국어 음성(gTTS zh-CN)과 발음 점수(병음으로 비교).
#                       언어 선택 버튼이 Streamlit 상단 바에 가려지던 문제 수정:
#                       제목 아래 줄로 옮기고 '배울 언어' 이름표와 함께 화면 너비로 크게 표시,
#                       화면 위쪽 여백을 늘림. 선택된 버튼 색을 앱 초록색으로 통일
#                       (.streamlit/config.toml 추가). 선택 버튼 높이 44px 이상.
#   v1.0.0 (2026-12-19) 첫 버전. 확인받은 시안(홈·경기·결과·카드 도감)대로 제작.
#                       시안의 제한 시간 10/5/3초는 듣는 시간까지 포함해
#                       10/6/4초로 조정.
# =============================================================================

import base64
import datetime
import difflib
import io
import json
import random
import re
import time
import unicodedata

import streamlit as st
import streamlit.components.v1 as components

import course
import storage
import voice
from scenes import LANGS, RARITY, ROUNDS, SEASONS, all_cards, card_id

APP_VERSION = "v1.4.0"

st.set_page_config(page_title="회화 킥오프", page_icon="⚽", layout="centered")

GREEN = "#1F7A4D"
INK = "#16211B"
MUTED = "#56645B"
ORANGE = "#E07A1F"
RED = "#C2410C"

st.markdown(
    f"""
<style>
.block-container {{max-width: 480px; padding-top: 4rem; padding-bottom: 3rem;}}
div[data-testid="stButtonGroup"] button {{min-height: 44px; font-size: 15px;}}
html, body, [class*="css"] {{font-family: 'Noto Sans KR', 'Noto Sans JP', sans-serif;}}
div.stButton > button {{width: 100%; min-height: 52px; border-radius: 14px; font-size: 16px; font-weight: 700;}}
div.stButton > button[kind="primary"] {{background: {GREEN}; border-color: {GREEN};}}
.opt div.stButton > button {{justify-content: flex-start; text-align: left;}}
.card {{background: #FFFFFF; border-radius: 16px; padding: 12px 14px; margin-bottom: 10px; color: {INK};}}
.dark {{background: {INK}; color: #FFFFFF; border-radius: 18px; padding: 14px 16px; margin-bottom: 10px;}}
.muted {{color: {MUTED}; font-size: 13px;}}
.big {{font-size: 22px; font-weight: 800;}}
.jp {{font-size: 22px; font-weight: 700;}}
.grid3 {{display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin-bottom: 10px;}}
.pcard {{border-radius: 14px; border: 2px solid #E2E7E3; background: #FFFFFF; padding: 8px; min-height: 104px;
         display: flex; flex-direction: column; justify-content: space-between; text-align: center;}}
.tag {{align-self: flex-start; font-size: 11px; font-weight: 700; color: #FFFFFF; border-radius: 6px; padding: 2px 6px;}}
</style>
""",
    unsafe_allow_html=True,
)

S = st.session_state
SPEEDS = {"느리게 0.7x": 0.7, "보통 1.0x": 1.0, "실전 1.2x": 1.2}
TIMES = {"넉넉히 10초": 10, "보통 6초": 6, "실전 4초": 4}
TOPICS = {"축구 경기": "soccer", "일상 회화": "daily"}


# ----------------------------------------------------------------------------
# 진행 저장 (주소창 ?s=...)
# ----------------------------------------------------------------------------
def load_progress():
    p = {"x": 0, "c": {}, "r": {}, "k": 0, "d": "", "m": "", "cp": {}, "pt": {}}
    raw = st.query_params.get("s")
    if raw:
        try:
            data = json.loads(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode())
            if isinstance(data, dict):
                p.update({k: data[k] for k in p if k in data})
        except Exception:
            pass
    return p


def save_progress():
    """지금 사용자의 진도를 사용자 목록에 넣고 저장해요 (GitHub 또는 이 화면)."""
    uid = S.get("uid")
    if not uid or "pdata" not in S:
        return
    for pr in S.pdata.get("profiles", []):
        if pr["id"] == uid:
            pr["p"], pr["lang"], pr["t"] = S.p, S.lang, time.time()
    sha = storage.save(S.pdata, S.get("psha"))
    if sha is None:
        st.toast("진도를 저장하지 못했어요. 인터넷 연결을 확인해 주세요.")
    else:
        S.psha = sha if sha != "local" else None


def blank_progress():
    return {"x": 0, "c": {}, "r": {}, "k": 0, "d": "", "m": "", "cp": {}, "pt": {}}


def today():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()


if "p" not in S:
    S.p = blank_progress()
    S.screen = "profiles"
    S.lang = "ja"
    S.topic = "soccer"
    S.speed = "보통 1.0x"
    S.help = "한글 발음"
    S.tlimit = "넉넉히 10초"
    S.match = None


def key():
    return f"{S.lang}-{S.topic}"


def has_card(cid):
    _, _, r, s = cid.split("-")
    bit = int(r) * 4 + int(s)
    return bool(S.p["c"].get(key_of(cid), 0) >> bit & 1)


def key_of(cid):
    a, b, _, _ = cid.split("-")
    return f"{a}-{b}"


def add_card(cid):
    _, _, r, s = cid.split("-")
    k = key_of(cid)
    S.p["c"][k] = S.p["c"].get(k, 0) | (1 << (int(r) * 4 + int(s)))


# ----------------------------------------------------------------------------
# 글자 도움: 로마자, 정규화
# ----------------------------------------------------------------------------
@st.cache_resource
def kakasi():
    import pykakasi
    return pykakasi.kakasi()


def romaji(text):
    try:
        return " ".join(x["hepburn"] for x in kakasi().convert(text) if any(ch.isalnum() for ch in x["hepburn"]))
    except Exception:
        return ""


def pinyin(text, tones=True):
    try:
        from pypinyin import Style, lazy_pinyin
        out = lazy_pinyin(text, style=Style.TONE if tones else Style.NORMAL, errors="ignore")
        return " ".join(x for x in out if x.strip())
    except Exception:
        return ""


def norm(text, lang):
    if lang == "ja":
        try:
            text = "".join(x["hira"] for x in kakasi().convert(text))
        except Exception:
            pass
        return "".join(ch for ch in text if unicodedata.category(ch)[0] in "LN")
    if lang == "zh":
        return pinyin(text, tones=False).replace(" ", "")
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in text if ch.isalnum())


def helper_line(lang, triple, help_mode, revealed=False):
    """상대 말이나 보기 아래에 보여 줄 도움 글자."""
    text, pron, mean = triple
    if revealed or help_mode == "한글 발음":
        if lang == "zh":
            return f"{voice.zh_hangul_plain(text)} · {mean}"
        return f"{voice.pron_plain(pron)} · {mean}"
    if help_mode == "로마자":
        return f"{romaji(text)} · {mean}"
    if help_mode == "병음":
        return f"{pinyin(text)} · {mean}"
    if help_mode == "뜻만":
        return mean
    return ""


def notation_html(lang, triple, help_mode, revealed=False):
    """현지 발음 한글 표기(성조·강세·약한 소리)를 그림으로 보여 줘요."""
    text, pron, mean = triple
    if revealed or help_mode == "한글 발음":
        if lang == "zh":
            return voice.zh_chips_html(text) + f"<div class='muted'>{mean}</div>"
        return f"<div style='font-size:16px;font-weight:600'>{voice.pron_html(pron)}</div><div class='muted'>{mean}</div>"
    line = helper_line(lang, triple, help_mode)
    return f"<div style='font-size:14px'>{line}</div>" if line else ""


def help_options():
    return {"ja": ["한글 발음", "로마자", "일본어만"],
            "es": ["한글 발음", "뜻만", "스페인어만"],
            "zh": ["한글 발음", "병음", "한자만"],
            "en": ["한글 발음", "뜻만", "영어만"]}[S.lang]


# ----------------------------------------------------------------------------
# 소리: 원어민 음성 재생(속도 조절), 음성 인식
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner=False, max_entries=500)
def tts(text, lang):
    from gtts import gTTS
    cfg = LANGS[lang]
    buf = io.BytesIO()
    gTTS(text=text, lang=cfg["tts"], tld=cfg["tld"]).write_to_fp(buf)
    return buf.getvalue()


def frame(html, height):
    """스크립트가 있는 작은 HTML 조각을 띄워요. 새 Streamlit은 st.iframe, 예전 버전은 components.html."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height)


def player(text, lang, rate, label="듣기"):
    try:
        mp3 = tts(text, lang)
    except Exception:
        st.caption("음성을 불러오지 못했어요. 잠시 뒤 다시 시도해 주세요.")
        return
    b64 = base64.b64encode(mp3).decode()
    frame(
        f"""
<div style="display:flex;align-items:center;gap:10px;font-family:sans-serif">
  <button id="b" style="height:44px;padding:0 18px;border:0;border-radius:22px;background:{GREEN};
     color:#fff;font-size:15px;font-weight:700;cursor:pointer">▶ {label} {rate}x</button>
  <audio id="a" src="data:audio/mpeg;base64,{b64}"></audio>
</div>
<script>
const a=document.getElementById('a');
document.getElementById('b').onclick=()=>{{a.currentTime=0;a.playbackRate={rate};a.preservesPitch=true;a.play();}};
</script>""",
        height=52,
    )


def recognize(wav, lang):
    import speech_recognition as sr
    rec = sr.Recognizer()
    with sr.AudioFile(io.BytesIO(wav)) as src:
        audio = rec.record(src)
    return rec.recognize_google(audio, language=LANGS[lang]["sr"])


def timer_bar(left, total):
    frame(
        f"""
<div style="font-family:sans-serif">
 <div style="display:flex;justify-content:space-between;font-size:12px;color:{MUTED}">
  <span>공이 오기까지</span><span id="t" style="font-weight:700;color:{RED}"></span></div>
 <div style="height:8px;border-radius:99px;background:#E2E7E3;margin-top:4px">
  <div id="f" style="height:8px;border-radius:99px;background:{ORANGE};width:100%"></div></div>
</div>
<script>
const total={total}, startLeft={left}, t0=Date.now();
function tick(){{
  const left=Math.max(0,startLeft-(Date.now()-t0)/1000);
  document.getElementById('t').textContent= left>0 ? left.toFixed(1)+'초' : '시간 끝';
  document.getElementById('f').style.width=(left/total*100)+'%';
  if(left>0) requestAnimationFrame(tick);
}}
tick();
</script>""",
        height=40,
    )


# ----------------------------------------------------------------------------
# 경기 진행
# ----------------------------------------------------------------------------
def next_round_index():
    return min(S.p["r"].get(key(), 0), len(ROUNDS[(S.lang, S.topic)]) - 1)


def make_options(lang, topic, r, s, seed):
    rounds = ROUNDS[(lang, topic)]
    right = rounds[r][1][s][3]
    pool = [sc[3] for rr, (_, scs) in enumerate(rounds) for ss, sc in enumerate(scs)
            if (rr, ss) != (r, s) and sc[3][2] != right[2]]
    rng = random.Random(f"{seed}-{lang}-{topic}-{r}-{s}")
    opts = [(right, True)] + [(o, False) for o in rng.sample(pool, 2)]
    rng.shuffle(opts)
    return opts


def start_match(scenes, retry=False):
    S.match = {
        "lang": S.lang, "topic": S.topic, "scenes": scenes, "i": 0, "retry": retry,
        "round": scenes[0][0], "us": 0, "them": 0, "combo": 0, "best": 0,
        "answered": None, "late": False, "q_start": None, "results": [], "shots": {},
        "xp": 0, "seed": random.randint(0, 10**6), "mission": False, "opened": False,
    }
    S.screen = "match"


def answer(idx, ok):
    m = S.match
    if m["answered"] is not None:
        return
    limit = TIMES[S.tlimit]
    late = (time.time() - (m["q_start"] or time.time())) > limit
    m["answered"], m["late"] = idx, late
    if ok and not late:
        m["us"] += 1
        m["combo"] += 1
        m["best"] = max(m["best"], m["combo"])
        m["xp"] += 20 if m["combo"] >= 3 else 10
    else:
        if not ok:
            m["them"] += 1
        m["combo"] = 0
    m["results"].append(ok and not late)


def next_scene():
    m = S.match
    m["i"] += 1
    m["answered"], m["late"], m["q_start"] = None, False, None
    if m["i"] >= len(m["scenes"]):
        finish_match()


def finish_match():
    m = S.match
    p = S.p
    k = f"{m['lang']}-{m['topic']}"
    win = m["us"] > m["them"]
    if win:
        m["xp"] += 20
    if not m["retry"] and win and m["round"] >= p["r"].get(k, 0):
        p["r"][k] = m["round"] + 1
    if m["best"] >= 3 and p.get("m") != str(today()):
        p["m"] = str(today())
        m["xp"] += 30
        m["mission"] = True
    m["new_cards"], m["got_cards"] = [], []
    for (r, s), good in zip(m["scenes"], m["results"]):
        if good:
            cid = card_id(m["lang"], m["topic"], r, s)
            m["got_cards"].append(cid)
            if not has_card(cid):
                m["new_cards"].append(cid)
                add_card(cid)
    d = today()
    if p["d"] != str(d):
        p["k"] = p["k"] + 1 if p["d"] == str(d - datetime.timedelta(days=1)) else 1
        p["d"] = str(d)
    p["x"] += m["xp"]
    save_progress()
    S.screen = "result"


def go(screen):
    S.screen = screen


# ----------------------------------------------------------------------------
# 화면 1: 홈
# ----------------------------------------------------------------------------
def screen_home():
    p = S.p
    level, in_level = p["x"] // 200 + 1, p["x"] % 200
    st.markdown(f"<div class='muted'>{S.get('uname', '')} · 연속 {p['k']}일째 · 레벨 {level} ({in_level}/200 XP)</div>"
                f"<div class='big'>회화 킥오프</div>", unsafe_allow_html=True)
    st.button("사용자 바꾸기", on_click=go, args=("profiles",), key="switch_user")
    names = {v["name"]: k for k, v in LANGS.items()}
    lang = st.segmented_control("배울 언어", list(names), default=LANGS[S.lang]["name"],
                                key="lang_pick", width="stretch")
    if lang:
        new = names[lang]
        if new != S.lang:
            S.lang = new
            S.help = "한글 발음"
            save_progress()
            st.rerun()

    mode = st.segmented_control("연습 방식", ["3년 과정", "킥오프 연습"], default=S.get("mode", "3년 과정"),
                                key="mode_pick", width="stretch", label_visibility="collapsed")
    if mode and mode != S.get("mode"):
        S.mode = mode
    if S.get("mode", "3년 과정") == "3년 과정":
        course_home()
        return

    topic = st.segmented_control("오늘의 경기장", list(TOPICS),
                                 default=[t for t, v in TOPICS.items() if v == S.topic][0], key="topic_pick")
    if topic and TOPICS[topic] != S.topic:
        S.topic = TOPICS[topic]
        st.rerun()

    rounds = ROUNDS[(S.lang, S.topic)]
    won = S.p["r"].get(key(), 0)
    boxes = ""
    for i, (name, _) in enumerate(rounds):
        if i < won:
            bg, fg, lab = GREEN, "#FFFFFF", f"승 · {name}"
        elif i == won:
            bg, fg, lab = "#FFFFFF", INK, f"{i + 1}R · {name}"
        else:
            bg, fg, lab = "#2B3A31", "#8A968E", f"{i + 1}R 잠김"
        boxes += (f"<div style='flex:1;min-height:34px;border-radius:8px;background:{bg};color:{fg};"
                  f"font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;"
                  f"text-align:center;padding:2px'>{lab}</div>")
    done = p.get("m") == str(today())
    mission = "완료" if done else "+30 XP"
    title = SEASONS[(S.lang, S.topic)]
    status = "시즌 우승! 아무 라운드나 다시 뛸 수 있어요" if won >= len(rounds) else f"{min(won, len(rounds) - 1) + 1}라운드 / {len(rounds)}"
    st.markdown(
        f"""<div class='dark'>
<div style='display:flex;justify-content:space-between;align-items:baseline'>
<b style='font-size:16px'>{title}</b><span style='font-size:12px;color:#A8D5B8'>{status}</span></div>
<div style='display:flex;gap:6px;margin:10px 0'>{boxes}</div>
<div style='display:flex;justify-content:space-between;font-size:13px;color:#D5DBD6'>
<span>오늘의 미션 · 3연속 콤보 만들기</span><b style='color:#FDBA74'>{mission}</b></div></div>""",
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("**난이도 조절**")
        sp = st.segmented_control("원어민 말 속도", list(SPEEDS), default=S.speed, key="speed_pick")
        if sp:
            S.speed = sp
        opts = help_options()
        hp = st.segmented_control("글자 도움", opts, default=S.help if S.help in opts else opts[0], key=f"help_pick_{S.lang}")
        if hp:
            S.help = hp
        tl = st.segmented_control("대답 제한 시간", list(TIMES), default=S.tlimit, key="time_pick")
        if tl:
            S.tlimit = tl

    total = len(all_cards(S.lang, S.topic))
    have = sum(has_card(c[0]) for c in all_cards(S.lang, S.topic))
    c1, c2 = st.columns([2, 3])
    with c1:
        st.button(f"표현 카드 {have}/{total}", on_click=go, args=("cards",))
    with c2:
        r = next_round_index()
        st.button(f"{r + 1}라운드 킥오프", type="primary",
                  on_click=start_match, args=([(r, s) for s in range(len(rounds[r][1]))],))
    if won >= len(rounds):
        pick = st.selectbox("다시 뛸 라운드", [f"{i + 1}R · {n}" for i, (n, _) in enumerate(rounds)])
        i = int(pick.split("R")[0]) - 1
        st.button("이 라운드 다시 뛰기", on_click=start_match, args=([(i, s) for s in range(len(rounds[i][1]))], True))
    st.caption(f"진도는 사용자별로 저장돼요. · {APP_VERSION}")


# ----------------------------------------------------------------------------
# 내 발음 비교 (녹음 → 원어민과 비교)
# ----------------------------------------------------------------------------
def segments_for(lang, triple):
    text, pron, _ = triple
    if lang == "zh":
        return [h for h, *_ in voice.zh_syllables(text)] or [text]
    if lang == "ja":
        return [w for w in re.split(r"[\s,.!?…、。！？]+", voice.pron_plain(pron)) if w] or [pron]
    return [w for w in re.split(r"[\s,.!?¡¿…]+", text) if w] or [text]


def listen_both(native_mp3, mine_wav):
    n64 = base64.b64encode(native_mp3).decode()
    m64 = base64.b64encode(mine_wav).decode()
    frame(
        f"""
<div style="display:flex;gap:6px;font-family:sans-serif">
 <button id="n" style="flex:1;height:44px;border:1.5px solid #D5DBD6;border-radius:12px;background:#fff;font-weight:700">원어민 듣기</button>
 <button id="m" style="flex:1;height:44px;border:1.5px solid #D5DBD6;border-radius:12px;background:#fff;font-weight:700">내 녹음</button>
 <button id="b" style="flex:1;height:44px;border:0;border-radius:12px;background:{INK};color:#fff;font-weight:700">번갈아 듣기</button>
</div>
<audio id="an" src="data:audio/mpeg;base64,{n64}"></audio>
<audio id="am" src="data:audio/wav;base64,{m64}"></audio>
<script>
const an=document.getElementById('an'), am=document.getElementById('am');
function play(a){{an.pause();am.pause();a.currentTime=0;a.play();}}
document.getElementById('n').onclick=()=>{{an.onended=null;play(an);}};
document.getElementById('m').onclick=()=>{{an.onended=null;play(am);}};
document.getElementById('b').onclick=()=>{{an.onended=()=>{{setTimeout(()=>play(am),400);}};play(an);}};
</script>""",
        height=52,
    )


def practice(triple, lang, key):
    """정답을 따라 말하면 원어민과 비교해 점수와 그래프를 보여 줘요. 종합 점수를 돌려줘요."""
    text = triple[0]
    wav = st.audio_input("따라 말하기: 녹음하면 원어민과 비교해요", key=f"mic-{key}")
    store = S.setdefault("compare", {})
    if wav is not None:
        data = wav.getvalue()
        sig = f"{key}-{len(data)}-{hash(data[-2000:])}"
        if store.get(key, {}).get("sig") != sig:
            with st.spinner("원어민 발음과 비교하는 중…"):
                segs = segments_for(lang, triple)
                try:
                    res = voice.compare(tts(text, lang), data, segs)
                except Exception:
                    res = None
                try:
                    heard = recognize(data, lang)
                    sound = round(difflib.SequenceMatcher(None, norm(heard, lang), norm(text, lang)).ratio() * 100)
                except Exception:
                    heard, sound = None, None
            store[key] = {"sig": sig, "res": res, "heard": heard, "sound": sound, "wav": data, "segs": segs}
    cur = store.get(key)
    if not cur:
        return None
    res, sound, heard = cur["res"], cur["sound"], cur["heard"]
    if res is None and sound is None:
        st.warning("목소리가 잘 안 잡혔어요. 조용한 곳에서 휴대폰 가까이 대고 다시 녹음해 보세요.")
        return None
    if res is not None and sound is not None:
        total = round(0.4 * sound + 0.4 * res["pitch"] + 0.2 * res["speed"])
    elif res is not None:
        total = round(0.65 * res["pitch"] + 0.35 * res["speed"])
    else:
        total = sound

    def bar(name, v):
        if v is None:
            return f"<span>{name}</span><span style='color:#8A968E'>측정 못 함</span><span></span>"
        col = "#4ADE80" if v >= 75 else "#FDBA74"
        return (f"<span>{name}</span><div style='height:6px;border-radius:99px;background:#2B3A31'>"
                f"<div style='height:6px;border-radius:99px;background:{col};width:{v}%'></div></div><span>{v}</span>")
    ring = GREEN if total >= 80 else ORANGE
    st.markdown(
        f"<div class='dark' style='display:flex;align-items:center;gap:14px'>"
        f"<div style='width:68px;height:68px;flex-shrink:0;border-radius:50%;border:6px solid {ring};box-sizing:border-box;"
        f"display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:800'>{total}</div>"
        f"<div style='flex:1'><div style='font-size:15px;font-weight:700;margin-bottom:6px'>원어민과 {total}% 닮았어요"
        f"{' · 슈팅 성공 +5 XP' if total >= 80 else ''}</div>"
        f"<div style='display:grid;grid-template-columns:52px 1fr 30px;gap:4px 8px;align-items:center;font-size:12px;color:#D5DBD6'>"
        f"{bar('소리', sound)}{bar('높낮이', res['pitch'] if res else None)}{bar('빠르기', res['speed'] if res else None)}</div></div></div>",
        unsafe_allow_html=True,
    )
    if res is not None:
        labels = cur["segs"] if len(cur["segs"]) <= 8 else [""] * len(cur["segs"])
        st.markdown(
            "<div class='card'><div style='display:flex;justify-content:space-between;font-size:13px'><b>목소리 높낮이</b>"
            f"<span class='muted'><b style='color:{GREEN}'>━</b> 원어민 &nbsp;<b style='color:{ORANGE}'>┅</b> 나</span></div>"
            + voice.graph_svg(res["nat"], res["mine"], labels) + "</div>",
            unsafe_allow_html=True,
        )
        chips = "".join(
            f"<div style='flex:1;min-width:64px;border-radius:10px;padding:6px 4px;text-align:center;"
            f"background:{'#EEF7F1' if ok else '#FFF4EC'}'><div style='font-weight:700'>{name}</div>"
            f"<div style='font-size:11px;font-weight:700;color:{GREEN if ok else RED}'>{tip}</div></div>"
            for name, tip, ok in res["fb"]
        )
        st.markdown(f"<div style='display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px'>{chips}</div>",
                    unsafe_allow_html=True)
        bad = [f"'{n}' {t}" for n, t, ok in res["fb"] if not ok]
        tips = []
        if bad:
            tips.append(", ".join(bad[:2]))
        if res["ratio"] > 1.3:
            tips.append("원어민보다 느려요. 조금 더 빠르게")
        elif res["ratio"] < 0.75:
            tips.append("원어민보다 빨라요. 조금 더 천천히")
        if tips:
            st.markdown(f"<div class='card' style='background:#FFF4EC;color:#9A3412'><b>{' · '.join(tips)}</b></div>",
                        unsafe_allow_html=True)
    if heard:
        st.caption(f"알아들은 말: {heard}")
    try:
        listen_both(tts(text, lang), cur["wav"])
    except Exception:
        st.audio(cur["wav"])
    return total


# ----------------------------------------------------------------------------
# 화면 2: 경기(대화 연습)
# ----------------------------------------------------------------------------
def screen_match():
    m = S.match
    lang, topic = m["lang"], m["topic"]
    r, s = m["scenes"][m["i"]]
    round_name, scenes = ROUNDS[(lang, topic)][r]
    sit, who, line, ans, rarity = scenes[s]
    if m["q_start"] is None:
        m["q_start"] = time.time()
    limit = TIMES[S.tlimit]
    rate = SPEEDS[S.speed]

    st.markdown(
        f"<div class='dark' style='text-align:center;padding:8px'>"
        f"<span style='font-size:12px;color:#A8D5B8'>우리</span> "
        f"<b style='font-size:22px'>&nbsp;{m['us']} : {m['them']}&nbsp;</b> "
        f"<span style='font-size:12px;color:#A8D5B8'>상대 · {round_name} {m['i'] + 1}/{len(m['scenes'])}</span></div>",
        unsafe_allow_html=True,
    )

    combo = m["combo"]
    combo_txt = f"{combo}연속 콤보" + (" · XP 2배" if combo >= 3 else "") if combo else "콤보 0"
    st.markdown(f"<span style='background:#FFEDD5;color:#9A3412;border-radius:999px;padding:5px 12px;"
                f"font-size:13px;font-weight:700'>{combo_txt}</span>", unsafe_allow_html=True)
    if m["answered"] is None:
        timer_bar(max(0.0, limit - (time.time() - m["q_start"])), limit)

    st.markdown(f"<div class='card' style='border:1.5px dashed #D5DBD6'><b>상황</b> · {sit}</div>",
                unsafe_allow_html=True)
    answered = m["answered"] is not None
    sub = notation_html(lang, line, S.help, revealed=answered)
    st.markdown(
        f"<div class='card'><div class='muted'>{who}</div><div class='jp'>{line[0]}</div>{sub}</div>",
        unsafe_allow_html=True,
    )
    player(line[0], lang, rate)

    st.markdown("**내 차례** · 뭐라고 대답할까요?")
    opts = make_options(lang, topic, r, s, m["seed"])
    for i, (o, ok) in enumerate(opts):
        lab = f"{'ABC'[i]}. {o[0]}"
        h = helper_line(lang, o, S.help, revealed=answered)
        if h:
            lab += f"   ({h})"
        if answered:
            mark = " ✓" if ok else (" ✗" if i == m["answered"] else "")
            st.button(lab + mark, key=f"o{m['i']}-{i}", disabled=True)
        else:
            st.button(lab, key=f"o{m['i']}-{i}", on_click=answer, args=(i, ok))

    if not answered:
        st.caption("시간 안에 고르면 공이 와요. 말 속도와 제한 시간은 홈 화면에서 바꿀 수 있어요.")
        st.button("경기 그만두고 홈으로", on_click=go, args=("home",))
        return

    picked_ok = opts[m["answered"]][1]
    if picked_ok and not m["late"]:
        title, color, bg = f"골!! {m['us']} : {m['them']}", GREEN, "#EEF7F1"
        body = "정답이에요. 아래에서 직접 외쳐 보면 슈팅 파워도 잴 수 있어요."
    elif picked_ok:
        title, color, bg = "정답이지만 늦었어요, 슛이 막혔어요", ORANGE, "#FFF4EC"
        body = f"{limit}초 안에 고르면 골이에요. 콤보가 끊겼어요."
    else:
        title, color, bg = "공을 뺏겼어요, 실점", RED, "#FFF4EC"
        body = "이 장면은 결과 화면의 다시 연습할 말에 들어가요."
    st.markdown(
        f"<div class='card' style='background:{bg}'><div style='font-size:20px;font-weight:800;color:{color}'>{title}</div>"
        f"<div>{body}</div><div style='margin-top:8px'>정답 <b class='jp' style='font-size:20px'>{ans[0]}</b></div>"
        f"{notation_html(lang, ans, S.help, revealed=True)}</div>",
        unsafe_allow_html=True,
    )
    st.caption(voice.LEGEND[lang])
    player(ans[0], lang, rate, label="정답 듣기")

    shot = practice(ans, lang, f"m-{m['seed']}-{m['i']}")
    if shot is not None and str(m["i"]) not in m["shots"]:
        m["shots"][str(m["i"])] = (shot, "")
        if shot >= 80:
            m["xp"] += 5

    last = m["i"] + 1 >= len(m["scenes"])
    st.button("경기 종료, 결과 보기" if last else "다음 장면", type="primary", on_click=next_scene)


# ----------------------------------------------------------------------------
# 화면 3: 결과
# ----------------------------------------------------------------------------
def card_html(cid, text, pron, mean, rarity, locked=False):
    if locked:
        return ("<div class='pcard' style='background:#ECEFEC;border-style:dashed;border-color:#C9D0CB'>"
                "<span class='tag' style='background:#9AA59E'>잠김</span><b style='font-size:18px'>?</b>"
                "<span class='muted' style='font-size:11px'>경기에서 얻기</span></div>")
    name, color = RARITY[rarity]
    return (f"<div class='pcard' style='border-color:{color}'><span class='tag' style='background:{color}'>{name}</span>"
            f"<b style='font-size:16px'>{text}</b><span class='muted' style='font-size:11px'>{pron}<br>{mean}</span></div>")


def open_pack():
    S.match["opened"] = True


def screen_result():
    m = S.match
    lang, topic = m["lang"], m["topic"]
    rounds = ROUNDS[(lang, topic)]
    name = rounds[m["round"]][0]
    res = "승리" if m["us"] > m["them"] else ("무승부" if m["us"] == m["them"] else "패배")
    sub = {"승리": "경기 MVP는 당신이에요.", "무승부": "한 골만 더 넣으면 이겨요. 다시 도전해 봐요.",
           "패배": "틀린 말만 다시 연습하고 재도전해 봐요."}[res]
    st.markdown(
        f"<div class='dark'><div style='font-size:13px;color:#A8D5B8;font-weight:700'>"
        f"{SEASONS[(lang, topic)]} · {name}{' (다시 연습)' if m['retry'] else ''}</div>"
        f"<div style='font-size:30px;font-weight:800'>{m['us']} : {m['them']} {res}</div>"
        f"<div style='color:#D5DBD6;font-size:14px'>{sub} 최고 콤보 {m['best']}연속.</div></div>",
        unsafe_allow_html=True,
    )
    shots = [v[0] for v in m["shots"].values()]
    avg = round(sum(shots) / len(shots)) if shots else "-"
    good = sum(m["results"])
    st.markdown(
        f"<div class='grid3'>"
        f"<div class='card' style='text-align:center'><div class='big'>{good}/{len(m['results'])}</div><div class='muted'>정답</div></div>"
        f"<div class='card' style='text-align:center'><div class='big'>{avg}</div><div class='muted'>슈팅 파워 평균</div></div>"
        f"<div class='card' style='text-align:center'><div class='big' style='color:{GREEN}'>+{m['xp']}</div>"
        f"<div class='muted'>XP{' (미션 포함)' if m['mission'] else ''}</div></div></div>",
        unsafe_allow_html=True,
    )

    st.markdown(f"**표현 카드 팩** · 새 카드 {len(m['new_cards'])}장")
    if not m["got_cards"]:
        st.caption("이번 경기에서는 카드를 얻지 못했어요. 시간 안에 맞히면 카드가 나와요.")
    elif not m["opened"]:
        st.button(f"눌러서 카드 {len(m['got_cards'])}장 열기", on_click=open_pack)
    else:
        html = "<div class='grid3'>"
        for cid in m["got_cards"]:
            _, _, r, s = cid.split("-")
            sc = rounds[int(r)][1][int(s)]
            html += card_html(cid, sc[3][0], voice.pron_plain(sc[3][1]) if lang != "zh" else voice.zh_hangul_plain(sc[3][0]), sc[3][2] + (" · NEW" if cid in m["new_cards"] else ""), sc[4])
        st.markdown(html + "</div>", unsafe_allow_html=True)

    wrong = [sc for sc, ok in zip(m["scenes"], m["results"]) if not ok]
    if wrong:
        with st.container(border=True):
            st.markdown(f"**다시 연습할 말 {len(wrong)}개**")
            for r, s in wrong:
                a = rounds[r][1][s][3]
                st.markdown(f"<span class='jp' style='font-size:18px'>{a[0]}</span> "
                            f"<span class='muted'>{voice.zh_hangul_plain(a[0]) if lang == 'zh' else voice.pron_plain(a[1])} · {a[2]}</span>", unsafe_allow_html=True)
                player(a[0], lang, SPEEDS[S.speed])

    won = S.p["r"].get(f"{lang}-{topic}", 0)
    if not m["retry"] and m["us"] > m["them"] and m["round"] + 1 < len(rounds) and won > m["round"]:
        st.success(f"{m['round'] + 2}라운드 열림 · {rounds[m['round'] + 1][0]}")
    c1, c2 = st.columns(2)
    with c1:
        if wrong:
            st.button("틀린 것만 다시", on_click=start_match, args=(wrong, True))
        else:
            st.button("카드 도감", on_click=go, args=("cards",))
    with c2:
        st.button("홈으로", type="primary", on_click=go, args=("home",))


# ----------------------------------------------------------------------------
# 화면 4: 표현 카드 도감
# ----------------------------------------------------------------------------
def screen_cards():
    st.markdown("<div class='big'>표현 카드 도감</div>", unsafe_allow_html=True)
    tab = st.segmented_control("상황", list(TOPICS), default=[t for t, v in TOPICS.items() if v == S.topic][0],
                               key="card_tab", label_visibility="collapsed")
    topic = TOPICS.get(tab, S.topic)
    cards = all_cards(S.lang, topic)
    have = [c for c in cards if has_card(c[0])]
    legend = sum(1 for c in have if c[4] == 2)
    st.markdown(
        f"<div class='dark'><b>{LANGS[S.lang]['name']} {len(have)} / {len(cards)}장</b>"
        f"<span style='float:right;color:#FDBA74'>전설 {legend} / {sum(1 for c in cards if c[4] == 2)}</span></div>",
        unsafe_allow_html=True,
    )
    html = "<div class='grid3'>"
    for c in cards:
        shown = voice.zh_hangul_plain(c[1]) if S.lang == "zh" else voice.pron_plain(c[2])
        html += card_html(c[0], c[1], shown, c[3], c[4], locked=not has_card(c[0]))
    st.markdown(html + "</div>", unsafe_allow_html=True)
    if have:
        names = [f"{c[1]}  ({c[3]})" for c in have]
        pick = st.selectbox("카드 골라 발음 연습하기", names)
        c = have[names.index(pick)]
        triple = (c[1], c[2], c[3])
        st.markdown(f"<div class='card'><div class='jp'>{c[1]}</div>{notation_html(S.lang, triple, '한글 발음', True)}</div>",
                    unsafe_allow_html=True)
        st.caption(voice.LEGEND[S.lang])
        player(c[1], S.lang, SPEEDS[S.speed])
        practice(triple, S.lang, f"card-{c[0]}")
    st.button("경기 뛰고 카드 더 모으기", type="primary", on_click=go, args=("home",))



# ----------------------------------------------------------------------------
# 3년 과정: 로드맵, 긴 대화, 승급 시험
# ----------------------------------------------------------------------------
def cp():
    return int(S.p.setdefault("cp", {}).get(S.lang, 0))


def passed():
    return int(S.p.setdefault("pt", {}).get(S.lang, 0))


def settings_box():
    with st.expander("난이도와 글자 도움"):
        sp = st.segmented_control("원어민 말 속도", list(SPEEDS), default=S.speed, key="c_speed")
        if sp:
            S.speed = sp
        opts = help_options()
        hp = st.segmented_control("글자 도움", opts, default=S.help if S.help in opts else opts[0], key=f"c_help_{S.lang}")
        if hp:
            S.help = hp


def start_scene(idx):
    S.dlg = {"lang": S.lang, "idx": idx, "pos": 0, "ans": {}, "right": 0, "asked": 0, "seed": random.randint(0, 10**6)}
    S.screen = "dialogue"


def start_exam(stage):
    S.exam = {"lang": S.lang, "stage": stage, "i": 0, "ok": 0, "ans": None, "seed": random.randint(0, 10**6)}
    S.screen = "exam"


def course_home():
    lang = S.lang
    done, ok_stage = cp(), passed()
    syl = course.syllabus()
    lv = course.LEVELS[lang]
    finished = done // course.PER_STAGE  # 장면을 다 끝낸 단계 수
    need_exam = done > 0 and done % course.PER_STAGE == 0 and ok_stage < finished
    cur_stage = finished if need_exam else min(course.STAGES, finished + 1)
    if done >= course.TOTAL and ok_stage >= course.STAGES:
        status = "3년 과정 완주! 아무 주나 다시 연습할 수 있어요"
    elif need_exam:
        status = f"{cur_stage}단계 장면을 다 끝냈어요. 승급 시험을 보면 다음 단계가 열려요"
    else:
        _, wk, k = course.locate(done)
        status = f"{cur_stage}단계 {syl[cur_stage - 1]['name']} · {wk}주차 {k + 1}번째 장면"
    pct = round(done / course.TOTAL * 100, 1)
    st.markdown(
        f"<div class='dark'><div style='display:flex;justify-content:space-between'><b>{status}</b></div>"
        f"<div style='height:6px;border-radius:99px;background:#2B3A31;margin:8px 0'>"
        f"<div style='height:6px;border-radius:99px;background:#4ADE80;width:{pct}%'></div></div>"
        f"<div style='font-size:13px;color:#D5DBD6'>전체 {done} / {course.TOTAL}장면 · 3년 뒤 목표 {lv[-1]} · 하루 10분</div></div>",
        unsafe_allow_html=True,
    )
    if need_exam:
        st.button(f"{cur_stage}단계 승급 시험 보기 (10문제, 7개 이상 통과)", type="primary",
                  on_click=start_exam, args=(cur_stage,))
    elif done < course.TOTAL:
        theme, sc = course.scene(lang, done)
        if sc:
            st.button(f"오늘의 10분 시작 · {sc.get('title', '')}", type="primary", on_click=start_scene, args=(done,))
            st.caption(f"이번 주 주제: {theme}")
        else:
            st.info("이 장면 자료를 준비하고 있어요. 조금 뒤에 다시 열어 주세요.")

    cards = ""
    for i, stg in enumerate(syl):
        n = i + 1
        if n < cur_stage or (n == cur_stage and ok_stage >= n):
            bg, fg, cls = INK, "#FFFFFF", "#FFFFFF"
        elif n == cur_stage:
            bg, fg, cls = GREEN, "#FFFFFF", "#EEF7F1"
        else:
            bg, fg, cls = "#D5DBD6", MUTED, "#F0F2F0"
        border = GREEN if n == cur_stage else "#E2E7E3"
        cards += (
            f"<div style='display:flex;gap:12px;align-items:center;border:2px solid {border};background:{cls};"
            f"border-radius:16px;padding:10px 12px;margin-bottom:8px'>"
            f"<div style='width:42px;height:42px;flex-shrink:0;border-radius:12px;background:{bg};color:{fg};display:flex;"
            f"flex-direction:column;align-items:center;justify-content:center;font-size:11px;font-weight:700;line-height:1.2'>"
            f"<span style='font-size:15px'>{n}</span>{lv[i]}</div>"
            f"<div style='flex:1'><div style='display:flex;justify-content:space-between'><b>{stg['name']}</b>"
            f"<span class='muted'>{course.STAGE_WHEN[i]}</span></div>"
            f"<div style='font-size:13px'>{course.STAGE_CAN[i]} · {stg['life']}</div></div></div>"
        )
    st.markdown(cards, unsafe_allow_html=True)

    with st.expander("주제 목록 보고 지난 장면 다시 하기"):
        open_stage = min(course.STAGES, max(1, ok_stage + 1))
        stg_pick = st.selectbox("단계", [f"{i + 1}단계 {s['name']}" for i, s in enumerate(syl)][:open_stage], key="rv_stage")
        sn = int(stg_pick.split("단계")[0])
        weeks = syl[sn - 1]["weeks"]
        wk_pick = st.selectbox("주", [f"{i + 1}주 · {t}" for i, t in enumerate(weeks)], key="rv_week")
        wn = int(wk_pick.split("주")[0])
        base = (sn - 1) * course.PER_STAGE + (wn - 1) * course.SCENES_PER_WEEK
        if base > done:
            st.caption("아직 열리지 않은 주예요. 순서대로 하면 열려요.")
        else:
            for k in range(course.SCENES_PER_WEEK):
                _, sc = course.scene(lang, base + k)
                if sc and base + k <= done:
                    st.button(f"{k + 1}. {sc.get('title', '')}", key=f"rv-{sn}-{wn}-{k}",
                              on_click=start_scene, args=(base + k,))
    settings_box()
    st.caption(f"진도는 사용자별로 저장돼요. · {APP_VERSION}")


def bubble(turn, lang, mine=False):
    who = "나" if mine else turn.get("who", "")
    triple = (turn["t"], turn.get("p", ""), turn["m"])
    sub = notation_html(lang, triple, S.help, revealed=mine)
    bg, align, rad = ("#EEF7F1", "flex-end", "14px 4px 14px 14px") if mine else ("#FFFFFF", "flex-start", "4px 14px 14px 14px")
    st.markdown(
        f"<div style='display:flex;justify-content:{align};margin-bottom:6px'>"
        f"<div style='max-width:92%;background:{bg};border-radius:{rad};padding:8px 12px'>"
        f"<div class='muted'>{who}</div><div class='jp' style='font-size:19px'>{turn['t']}</div>{sub}</div></div>",
        unsafe_allow_html=True,
    )


def pick_turn(i, ok):
    d = S.dlg
    if d["pos"] in d["ans"]:
        return
    d["ans"][d["pos"]] = (i, ok)
    d["asked"] += 1
    if ok:
        d["right"] += 1


def advance():
    S.dlg["pos"] += 1


def finish_scene():
    d = S.dlg
    lang, idx = d["lang"], d["idx"]
    xp = 5 + d["right"] * 5
    S.p["x"] += xp
    cpd = S.p.setdefault("cp", {})
    if idx == cpd.get(lang, 0):
        cpd[lang] = idx + 1
    today_s = str(today())
    if S.p["d"] != today_s:
        S.p["k"] = S.p["k"] + 1 if S.p["d"] == str(today() - datetime.timedelta(days=1)) else 1
        S.p["d"] = today_s
    save_progress()
    d["xp"] = xp
    d["done"] = True


def screen_dialogue():
    d = S.dlg
    lang, idx = d["lang"], d["idx"]
    theme, sc = course.scene(lang, idx)
    if not sc:
        S.screen = "home"
        st.rerun()
    stage, wk, k = course.locate(idx)
    turns = sc["turns"]
    st.markdown(
        f"<div class='muted'>{stage}단계 · {wk}주차 {k + 1}/5 · {theme}</div>"
        f"<div class='big' style='font-size:20px'>{sc.get('title', '')}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(f"<div class='card' style='border:1.5px dashed #D5DBD6'><b>상황</b> · {sc.get('sit', '')}</div>",
                unsafe_allow_html=True)
    rate = SPEEDS[S.speed]
    for i, t in enumerate(turns[: d["pos"] + 1]):
        if t["s"] == "them":
            bubble(t, lang)
            if i == d["pos"]:
                player(t["t"], lang, rate)
        else:
            if i < d["pos"] or i in d["ans"]:
                bubble(t, lang, mine=True)
                if i in d["ans"] and not d["ans"][i][1]:
                    st.markdown(f"<div class='muted' style='color:{RED};text-align:right'>고른 답은 흐름에 안 맞았어요. 정답은 위 문장이에요.</div>",
                                unsafe_allow_html=True)
            if i == d["pos"] and i not in d["ans"]:
                st.markdown("**내 차례** · 이어지는 말을 골라요")
                opts = [((t["t"], t.get("p", ""), t["m"]), True)] + [((x[0], x[1], x[2]), False) for x in t.get("x", [])]
                random.Random(f"{d['seed']}-{i}").shuffle(opts)
                for j, (o, ok) in enumerate(opts):
                    lab = f"{'ABC'[j]}. {o[0]}"
                    h = helper_line(lang, o, S.help)
                    if h and S.help != "한글 발음":
                        lab += f"   ({h})"
                    elif S.help == "한글 발음":
                        lab += f"   ({o[2]})"
                    st.button(lab, key=f"d{idx}-{i}-{j}", on_click=pick_turn, args=(j, ok))
            elif i == d["pos"]:
                player(t["t"], lang, rate, label="정답 듣기")
                with st.expander("말로 따라 해 보기 (내 발음 비교)"):
                    practice((t["t"], t.get("p", ""), t["m"]), lang, f"c-{lang}-{idx}-{i}")
    cur = turns[d["pos"]]
    waiting = cur["s"] == "me" and d["pos"] not in d["ans"]
    if d.get("done"):
        st.success(f"장면 완료! 정답 {d['right']}/{d['asked']} · +{d['xp']} XP")
        c1, c2 = st.columns(2)
        nxt = cp()
        with c1:
            st.button("로드맵으로", on_click=go, args=("home",))
        with c2:
            if nxt < course.TOTAL and course.locate(nxt)[0] <= passed() + 1 and course.scene(lang, nxt)[1]:
                st.button("다음 장면", type="primary", on_click=start_scene, args=(nxt,))
    elif not waiting:
        if d["pos"] + 1 < len(turns):
            st.button("다음 말", type="primary", on_click=advance)
        else:
            st.button("장면 끝내기", type="primary", on_click=finish_scene)
    if not d.get("done"):
        settings_box()
        st.button("그만두고 로드맵으로", on_click=go, args=("home",))


def exam_answer(ok):
    e = S.exam
    if e["ans"] is None:
        e["ans"] = ok
        if ok:
            e["ok"] += 1


def exam_next():
    S.exam["i"] += 1
    S.exam["ans"] = None


def screen_exam():
    e = S.exam
    lang, stage = e["lang"], e["stage"]
    qs = course.exam_questions(lang, stage, 10, e["seed"])
    if not qs:
        S.screen = "home"
        st.rerun()
    if e["i"] >= len(qs):
        need = max(1, round(len(qs) * 0.7))
        if e["ok"] >= need:
            if S.p.setdefault("pt", {}).get(lang, 0) < stage:
                S.p["pt"][lang] = stage
                S.p["x"] += 100
                save_progress()
            nxt = course.syllabus()[stage]["name"] if stage < course.STAGES else None
            st.balloons()
            st.success(f"승급 시험 통과! {e['ok']}/{len(qs)}" + (f" · {stage + 1}단계 {nxt}로 올라가요 (+100 XP)" if nxt else " · 3년 과정을 모두 마쳤어요"))
        else:
            st.warning(f"{e['ok']}/{len(qs)}개 맞았어요. {need}개 이상이면 통과예요. 지난 주제를 복습하고 다시 도전해 봐요.")
            st.button("다시 도전", on_click=start_exam, args=(stage,))
        st.button("로드맵으로", type="primary", on_click=go, args=("home",))
        return
    sit, prev, t = qs[e["i"]]
    st.markdown(f"<div class='muted'>{stage}단계 승급 시험 · {e['i'] + 1}/{len(qs)} · 맞힌 개수 {e['ok']}</div>"
                f"<div class='card' style='border:1.5px dashed #D5DBD6'><b>상황</b> · {sit}</div>", unsafe_allow_html=True)
    if prev:
        bubble(prev, lang, mine=prev.get("s") == "me")
        player(prev["t"], lang, SPEEDS[S.speed])
    st.markdown("**이어지는 말을 골라요**")
    opts = [((t["t"], t.get("p", ""), t["m"]), True)] + [((x[0], x[1], x[2]), False) for x in t.get("x", [])]
    random.Random(f"{e['seed']}-{e['i']}").shuffle(opts)
    for j, (o, ok) in enumerate(opts):
        mark = ""
        if e["ans"] is not None:
            mark = " ✓" if ok else ""
        st.button(f"{'ABC'[j]}. {o[0]}{mark}", key=f"x{e['i']}-{j}", on_click=exam_answer, args=(ok,),
                  disabled=e["ans"] is not None)
    if e["ans"] is not None:
        if e["ans"]:
            st.success("정답!")
        else:
            st.error(f"정답은 {t['t']} ({t['m']})")
        st.button("다음 문제", type="primary", on_click=exam_next)


# ----------------------------------------------------------------------------
# 사용자 고르기 (사람마다 진도 따로)
# ----------------------------------------------------------------------------
def choose_user(pid):
    for pr in S.pdata.get("profiles", []):
        if pr["id"] == pid:
            S.uid, S.uname = pid, pr["name"]
            p = blank_progress()
            p.update(pr.get("p") or {})
            S.p = p
            S.lang = pr.get("lang", "ja")
            S.help = "한글 발음"
            S.match = None
            for k in ("dlg", "exam", "lang_pick", "compare"):
                S.pop(k, None)
            S.screen = "home"


def profile_line(pr):
    lang = pr.get("lang", "ja")
    p = pr.get("p") or {}
    done = int((p.get("cp") or {}).get(lang, 0))
    if done == 0:
        where = "아직 시작 전"
    else:
        stg, wk, _ = course.locate(min(done, course.TOTAL - 1))
        where = f"{stg}단계 {wk}주차"
    pct = round(done / course.TOTAL * 100)
    return LANGS[lang]["name"], where, pct, int(p.get("k", 0))


def screen_profiles():
    if "pdata" not in S or st.session_state.get("_reload_profiles"):
        data, sha = storage.load()
        if data is None:
            st.error("진도 저장소를 읽지 못했어요. 인터넷 연결이나 GitHub 토큰 설정을 확인해 주세요.")
            st.button("다시 시도", on_click=lambda: S.update(_reload_profiles=True))
            return
        S.pdata, S.psha = data, sha
        S._reload_profiles = False
    st.markdown("<div class='muted'>회화 킥오프</div><div class='big' style='font-size:26px'>누가 공부할까요?</div>",
                unsafe_allow_html=True)
    if not storage.enabled():
        st.warning("GitHub 저장 설정이 아직 없어서, 진도가 이 화면을 연 동안만 기억돼요.")
    profs = S.pdata.get("profiles", [])
    for pr in profs:
        lang_name, where, pct, streak = profile_line(pr)
        st.markdown(
            f"<div class='card' style='display:flex;gap:12px;align-items:center;margin-bottom:4px'>"
            f"<div style='width:52px;height:52px;flex-shrink:0;border-radius:50%;background:{pr.get('color', GREEN)};color:#fff;"
            f"display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800'>{pr['name'][:1]}</div>"
            f"<div style='flex:1'><b style='font-size:17px'>{pr['name']}</b>"
            f"<div class='muted'>{lang_name} · {where} · 연속 {streak}일</div>"
            f"<div style='height:6px;border-radius:99px;background:#E2E7E3;margin-top:4px'>"
            f"<div style='height:6px;border-radius:99px;background:{GREEN};width:{pct}%'></div></div></div></div>",
            unsafe_allow_html=True,
        )
        st.button(f"{pr['name']} 시작하기", key=f"pick-{pr['id']}", type="primary", on_click=choose_user, args=(pr["id"],))
    if len(profs) < storage.MAX_USERS:
        with st.form("add_user", clear_on_submit=True):
            name = st.text_input("새 사용자 이름", max_chars=12, placeholder="예: 민수")
            if st.form_submit_button(f"+ 사용자 추가 ({len(profs)}/{storage.MAX_USERS}명)") and name.strip():
                if any(p["name"] == name.strip() for p in profs):
                    st.warning("같은 이름이 이미 있어요.")
                else:
                    storage.new_profile(S.pdata, name.strip())
                    sha = storage.save(S.pdata, S.get("psha"))
                    if sha is None:
                        st.error("저장하지 못했어요. 잠시 뒤 다시 해 주세요.")
                    else:
                        S.psha = sha if sha != "local" else None
                        st.rerun()
    if profs:
        with st.expander("이름 바꾸기·사용자 지우기"):
            names = [p["name"] for p in profs]
            who = st.selectbox("사용자", names, key="mg_who")
            pr = profs[names.index(who)]
            newname = st.text_input("새 이름", value=pr["name"], max_chars=12, key=f"mg_name_{pr['id']}")
            if st.button("이름 바꾸기", key="mg_rename") and newname.strip():
                pr["name"], pr["t"] = newname.strip(), time.time()
                S.psha = storage.save(S.pdata, S.get("psha")) or S.get("psha")
                st.rerun()
            sure = st.checkbox(f"{pr['name']}의 진도를 모두 지우는 데 동의해요", key=f"mg_sure_{pr['id']}")
            if st.button("사용자 지우기", key="mg_del", disabled=not sure):
                S.pdata["profiles"] = [p for p in profs if p["id"] != pr["id"]]
                S.pdata.setdefault("deleted", []).append(pr["id"])
                S.psha = storage.save(S.pdata, S.get("psha")) or S.get("psha")
                st.rerun()
    st.caption(APP_VERSION)


# ----------------------------------------------------------------------------
if S.screen in ("match", "result") and S.match is None:
    S.screen = "home"
if (S.screen == "dialogue" and "dlg" not in S) or (S.screen == "exam" and "exam" not in S):
    S.screen = "home"
if S.screen != "profiles" and "uid" not in S:
    S.screen = "profiles"
{"profiles": screen_profiles, "home": screen_home, "match": screen_match, "result": screen_result, "cards": screen_cards,
 "dialogue": screen_dialogue, "exam": screen_exam}[S.screen]()
