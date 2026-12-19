# =============================================================================
# 회화 킥오프 - 사용자별 진도 저장 (storage.py)
# 버전: v1.3.0 (2026-12-19)
#
# 이 파일에 있는 것
#   - 사용자(최대 6명) 목록과 사람마다의 진도를 profiles.json 하나에 담아요.
#   - Streamlit 비밀 설정에 GitHub 토큰이 있으면 진도 전용 GitHub 저장소에 저장해요.
#       [github]
#       token = "github_pat_..."   (그 저장소 Contents 읽기·쓰기만 허용한 토큰)
#       repo = "zugracefug1/conversation-kickoff-data"
#     앱 저장소가 아니라 따로 둔 저장소라, 저장해도 앱이 다시 시작되지 않아요.
#   - 토큰이 없으면 이 화면을 연 동안만 기억해요(새로고침하면 사라져요).
#   - 두 기기에서 동시에 저장해 충돌하면, 최신 파일을 다시 읽어 사용자별로
#     더 나중에 저장된 쪽을 남기고 다시 저장해요.
#
# 변경 이력
#   v1.3.0 (2026-12-19) 첫 버전
# =============================================================================

import base64
import json
import time

import requests
import streamlit as st

FILE = "profiles.json"
COLORS = ["#1F7A4D", "#E07A1F", "#2563EB", "#7C3AED", "#C2410C", "#0F766E"]
MAX_USERS = 6


def _cfg():
    try:
        g = st.secrets["github"]
        return g["token"], g["repo"]
    except Exception:
        return None, None


def enabled():
    return _cfg()[0] is not None


def _api(method, data=None):
    token, repo = _cfg()
    url = f"https://api.github.com/repos/{repo}/contents/{FILE}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    if method == "GET":
        return requests.get(url, headers=headers, timeout=15)
    return requests.put(url, headers=headers, json=data, timeout=20)


def empty():
    return {"profiles": []}


def load():
    """(데이터, sha). 실패하면 (None, None)."""
    if not enabled():
        return st.session_state.setdefault("_local_profiles", empty()), None
    try:
        r = _api("GET")
        if r.status_code == 404:
            return empty(), None
        r.raise_for_status()
        js = r.json()
        data = json.loads(base64.b64decode(js["content"]).decode("utf-8"))
        return data, js["sha"]
    except Exception:
        return None, None


def _merge(remote, mine):
    by = {p["id"]: p for p in remote.get("profiles", [])}
    for p in mine.get("profiles", []):
        q = by.get(p["id"])
        if q is None or p.get("t", 0) >= q.get("t", 0):
            by[p["id"]] = p
    deleted = set(mine.get("deleted", [])) | set(remote.get("deleted", []))
    return {"profiles": [p for p in by.values() if p["id"] not in deleted], "deleted": sorted(deleted)}


def save(data, sha):
    """저장하고 새 sha를 돌려줘요. 실패하면 None."""
    if not enabled():
        st.session_state["_local_profiles"] = data
        return "local"
    body = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
    for _ in range(3):
        payload = {"message": "진도 저장", "content": base64.b64encode(body).decode()}
        if sha:
            payload["sha"] = sha
        try:
            r = _api("PUT", payload)
        except Exception:
            return None
        if r.status_code in (200, 201):
            return r.json()["content"]["sha"]
        if r.status_code in (409, 422):
            remote, sha = load()
            if remote is None:
                return None
            data = _merge(remote, data)
            body = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
            continue
        return None
    return None


def new_profile(data, name):
    n = len(data.get("profiles", []))
    pid = f"u{int(time.time() * 1000)}"
    data.setdefault("profiles", []).append(
        {"id": pid, "name": name, "color": COLORS[n % len(COLORS)], "lang": "ja", "p": {}, "t": time.time()}
    )
    return pid
