# =============================================================================
# 회화 킥오프 - 발음 표기와 발음 비교 (voice.py)
# 버전: v1.2.0 (2026-12-19)
#
# 이 파일에 있는 것
#   1) 한글 발음 표기
#      - 중국어: 병음(pypinyin)을 현지 소리에 가까운 한글로 바꾸고 성조 화살표를 붙여요.
#        1성 →, 2성 ↗, 3성 ↘↗, 4성 ↘, 경성 · (3성 연속 같은 성조 변화도 반영)
#        b·d·g·z·s 같은 소리는 바람 없는 된소리(ㅃ·ㄸ·ㄲ·ㅉ·ㅆ)로 적어요.
#      - 일본어·스페인어·영어: scenes.py에 적은 발음을 읽어
#        [강세]는 크고 진하게, (약한 소리)는 흐리게 그려요.
#   2) 발음 비교 (내 녹음 vs 원어민 음성)
#      - 목소리 높낮이(음높이)를 자기상관 방식으로 뽑아 반음 단위로 바꿔요.
#        남녀 목소리 차이가 없도록 각자 평균 높이를 0으로 맞춰요.
#      - 높낮이 점수: 두 선의 평균 차이(반음)로 계산
#      - 빠르기 점수: 말한 길이 비율로 계산
#      - 소리 점수: 음성 인식으로 알아들은 말과 정답이 얼마나 같은지
#      - 구간별 피드백: 음절(또는 단어) 수만큼 나눠 오르내림을 비교
#      - 그래프: 원어민(초록 실선)과 나(주황 점선)를 겹친 SVG
#
# 변경 이력
#   v1.2.0 (2026-12-19) 첫 버전
# =============================================================================

import io
import re

import numpy as np

TONE_MARK = {"1": "→", "2": "↗", "3": "↘↗", "4": "↘", "5": "·"}

# 병음 첫소리 → 한글 첫소리(초성 번호). 바람 없는 소리는 된소리로 적어요.
CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
INITIAL = {
    "b": "ㅃ", "p": "ㅍ", "m": "ㅁ", "f": "ㅍ", "d": "ㄸ", "t": "ㅌ", "n": "ㄴ", "l": "ㄹ",
    "g": "ㄲ", "k": "ㅋ", "h": "ㅎ", "j": "ㅈ", "q": "ㅊ", "x": "ㅆ",
    "zh": "ㅈ", "ch": "ㅊ", "sh": "ㅅ", "r": "ㄹ", "z": "ㅉ", "c": "ㅊ", "s": "ㅆ",
}
# 병음 끝소리 → (첫소리 없을 때, 첫소리 있을 때)
FINAL = {
    "a": ("아", "아"), "o": ("오", "오"), "e": ("어", "어"), "ai": ("아이", "아이"), "ei": ("에이", "에이"),
    "ao": ("아오", "아오"), "ou": ("어우", "어우"), "an": ("안", "안"), "en": ("언", "언"),
    "ang": ("앙", "앙"), "eng": ("엉", "엉"), "ong": ("옹", "옹"), "er": ("얼", "얼"),
    "i": ("이", "이"), "ia": ("야", "야"), "ie": ("예", "이에"), "iao": ("야오", "야오"),
    "iou": ("요우", "이우"), "ian": ("옌", "이엔"), "in": ("인", "인"), "iang": ("양", "양"),
    "ing": ("잉", "잉"), "iong": ("용", "융"), "u": ("우", "우"), "ua": ("와", "와"),
    "uo": ("워", "워"), "uai": ("와이", "와이"), "uei": ("웨이", "웨이"), "uan": ("완", "완"),
    "uen": ("원", "운"), "uang": ("왕", "왕"), "ueng": ("웡", "웡"),
    "v": ("위", "위"), "ve": ("위에", "위에"), "van": ("위엔", "위엔"), "vn": ("윈", "윈"),
}
BUZZ = {"zh": "즈", "ch": "츠", "sh": "스", "r": "르", "z": "쯔", "c": "츠", "s": "쓰"}


def _with_initial(text, cons):
    """한글 첫 글자의 첫소리(ㅇ)를 cons로 바꿔요."""
    ch = text[0]
    code = ord(ch) - 0xAC00
    if code < 0 or code > 11171:
        return text
    v, t = (code // 28) % 21, code % 28
    l = CHO.index(cons)
    return chr(0xAC00 + (l * 21 + v) * 28 + t) + text[1:]


def zh_syllables(text):
    """중국어 문장 → [(한자, 한글 발음, 성조 화살표, 병음)]"""
    try:
        from pypinyin import Style, lazy_pinyin
    except Exception:
        return []
    _custom_words()
    hanzi = [ch for ch in text if "\u4e00" <= ch <= "\u9fff"]
    if not hanzi:
        return []
    phrase = "".join(hanzi)
    try:
        tone3 = lazy_pinyin(phrase, style=Style.TONE3, neutral_tone_with_five=True, tone_sandhi=True)
    except TypeError:
        tone3 = lazy_pinyin(phrase, style=Style.TONE3, neutral_tone_with_five=True)
    marks = lazy_pinyin(phrase, style=Style.TONE, tone_sandhi=True) if _has_sandhi() else lazy_pinyin(phrase, style=Style.TONE)
    inits = lazy_pinyin(phrase, style=Style.INITIALS, strict=True)
    fins = lazy_pinyin(phrase, style=Style.FINALS, strict=True)
    out = []
    for h, t3, mk, ini, fin in zip(hanzi, tone3, marks, inits, fins):
        if h == "儿" and out and fin in ("er", "r"):
            # 얼화(儿): 앞 글자에 ㄹ 받침으로 붙여요. 예) 哪儿 → 날
            ph, pko, pmark, ppy = out[-1]
            code = ord(pko[-1]) - 0xAC00
            if 0 <= code <= 11171 and code % 28 == 0:
                pko = pko[:-1] + chr(ord(pko[-1]) + 8)
            out[-1] = (ph + h, pko, pmark, ppy + "r")
            continue
        tone = t3[-1] if t3 and t3[-1].isdigit() else "5"
        if fin == "i" and ini in BUZZ:
            ko = BUZZ[ini]
        else:
            zero, withi = FINAL.get(fin, (fin, fin))
            ko = _with_initial(withi, INITIAL[ini]) if ini in INITIAL else zero
        out.append((h, ko, TONE_MARK.get(tone, "·"), mk))
    return out


_LOADED = []


def _custom_words():
    """pypinyin이 경성을 놓치는 낱말을 바로잡아요."""
    if _LOADED:
        return
    try:
        from pypinyin import load_phrases_dict
        load_phrases_dict({
            "谢谢": [["xiè"], ["xie"]], "哪儿": [["nǎ"], ["er"]], "这边": [["zhè"], ["biān"]],
            "什么": [["shén"], ["me"]], "怎么": [["zěn"], ["me"]], "没关系": [["méi"], ["guān"], ["xi"]],
            "别的": [["bié"], ["de"]], "袋子": [["dài"], ["zi"]], "认识": [["rèn"], ["shi"]],
        })
    except Exception:
        pass
    _LOADED.append(1)


def _has_sandhi():
    try:
        from pypinyin import Style, lazy_pinyin
        lazy_pinyin("你好", style=Style.TONE, tone_sandhi=True)
        return True
    except Exception:
        return False


def zh_chips_html(text, show_hangul=True):
    """중국어 성조 칩(한자 위에 화살표, 아래 한글·병음)."""
    syl = zh_syllables(text)
    if not syl:
        return ""
    cells = ""
    for h, ko, mark, py in syl:
        light = mark == "·"
        cells += (
            "<div style='min-width:44px;border-radius:10px;background:#F6F7F4;padding:4px 6px;"
            "display:flex;flex-direction:column;align-items:center'>"
            f"<span style='font-size:15px;font-weight:800;color:#C2410C'>{mark}</span>"
            f"<span style='font-size:17px;font-weight:700'>{h}</span>"
            + (f"<span style='font-size:{13 if light else 15}px;font-weight:700;color:{'#8A968E' if light else '#16211B'}'>{ko}</span>" if show_hangul else "")
            + f"<span style='font-size:11px;color:#56645B'>{py}</span></div>"
        )
    return f"<div style='display:flex;gap:5px;flex-wrap:wrap;margin:4px 0'>{cells}</div>"


def zh_hangul_plain(text):
    return " ".join(ko + mark for _, ko, mark, _ in zh_syllables(text))


def pron_html(pron):
    """[강세] → 크고 진하게, (약한 소리) → 흐리게."""
    safe = pron.replace("<", "&lt;").replace(">", "&gt;")
    safe = re.sub(r"\[([^\]]+)\]", r"<b style='font-size:1.25em;color:#C2410C'>\1</b>", safe)
    safe = re.sub(r"\(([^)]+)\)", r"<span style='color:#9AA59E;font-size:0.85em'>\1</span>", safe)
    return safe


def pron_plain(pron):
    return re.sub(r"[\[\]()]", "", pron)


LEGEND = {
    "zh": "→ 1성 높게 쭉 · ↗ 2성 쭉 올리기 · ↘↗ 3성 낮게 눌렀다 살짝 올리기 · ↘ 4성 위에서 툭 · · 경성 짧고 가볍게",
    "ja": "회색 작은 글자는 거의 안 들리게 · '-'는 한 박자 늘이기 · 높낮이는 아래 원어민 그래프를 따라 해요",
    "es": "주황 큰 글자가 강세 · p·t·k는 바람 없이 ㅃ·ㄸ·ㄲ처럼 · r은 혀끝을 한 번 튕기기",
    "en": "주황 큰 글자가 강세(세게·길게·높게) · 나머지는 약하고 짧게 · 단어 끝 자음은 다음 모음에 붙여 읽기",
}


# ----------------------------------------------------------------------------
# 소리 분석
# ----------------------------------------------------------------------------
SR = 16000


def load_audio(data):
    import soundfile as sf
    y, sr = sf.read(io.BytesIO(data), dtype="float32", always_2d=False)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR and len(y) > 1:
        n = int(len(y) * SR / sr)
        y = np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype("float32")
    return y


def pitch_track(y):
    """10ms마다 목소리 높이(Hz). 목소리가 없으면 nan."""
    frame, hop = 640, 160
    if len(y) < frame:
        return np.array([])
    starts = range(0, len(y) - frame, hop)
    rms = np.array([np.sqrt(np.mean(y[i:i + frame] ** 2)) for i in starts])
    thr = max(rms.max() * 0.12, 1e-4)
    lo, hi = SR // 420, SR // 70
    out = []
    for i, e in zip(starts, rms):
        if e < thr:
            out.append(np.nan)
            continue
        x = y[i:i + frame] - y[i:i + frame].mean()
        spec = np.fft.rfft(x, 2 * frame)
        ac = np.fft.irfft(spec * np.conj(spec))[:frame]
        if ac[0] <= 0:
            out.append(np.nan)
            continue
        seg = ac[lo:hi]
        k = int(np.argmax(seg))
        if seg[k] / ac[0] < 0.35:
            out.append(np.nan)
            continue
        lag = k + lo
        if 0 < k < len(seg) - 1:
            a, b, c = seg[k - 1], seg[k], seg[k + 1]
            den = a - 2 * b + c
            if den != 0:
                lag += 0.5 * (a - c) / den
        out.append(SR / lag)
    return np.array(out)


def contour(y, n=100):
    """목소리 구간만 잘라 n칸으로 맞춘 반음 곡선과 말한 길이(초)."""
    f0 = pitch_track(y)
    idx = np.where(~np.isnan(f0))[0]
    if len(idx) < 5:
        return None, 0.0
    f0 = f0[idx[0]: idx[-1] + 1]
    dur = len(f0) * 0.01
    good = ~np.isnan(f0)
    st = np.full(len(f0), np.nan)
    st[good] = 12 * np.log2(f0[good] / np.median(f0[good]))
    # 빈칸은 앞뒤로 이어 붙이고, 튀는 값은 중앙값으로 다듬어요
    xs = np.arange(len(st))
    st = np.interp(xs, xs[good], st[good])
    sm = np.array([np.median(st[max(0, i - 2): i + 3]) for i in range(len(st))])
    res = np.interp(np.linspace(0, len(sm) - 1, n), xs, sm)
    return res, dur


def compare(native_bytes, mine_bytes, segments):
    """원어민과 내 소리 비교. segments = 구간 이름 목록."""
    nat, nd = contour(load_audio(native_bytes))
    mine, md = contour(load_audio(mine_bytes))
    if nat is None or mine is None:
        return None
    diff = float(np.mean(np.abs(nat - mine)))
    pitch_score = int(max(0, min(100, round(100 - diff * 14))))
    ratio = md / nd if nd else 1.0
    speed_score = int(max(0, min(100, round(100 - abs(np.log2(ratio)) * 90))))
    fb = []
    k = max(1, len(segments))
    for i, name in enumerate(segments or ["전체"]):
        a, b = int(i * 100 / k), int((i + 1) * 100 / k)
        ns, ms = nat[a:b], mine[a:b]
        n_slope, m_slope = ns[-1] - ns[0], ms[-1] - ms[0]
        gap = float(np.mean(ms) - np.mean(ns))
        if n_slope > 1.5 and m_slope < n_slope - 1.5:
            tip, ok = "끝을 더 올려요", False
        elif n_slope < -1.5 and m_slope > n_slope + 1.5:
            tip, ok = "위에서 더 떨어뜨려요", False
        elif gap < -2:
            tip, ok = "더 높게", False
        elif gap > 2:
            tip, ok = "더 낮게", False
        else:
            tip, ok = "좋아요", True
        fb.append((name, tip, ok))
    return {"pitch": pitch_score, "speed": speed_score, "ratio": ratio, "nat": nat, "mine": mine, "fb": fb}


def graph_svg(nat, mine, labels):
    w, h = 318, 120

    def pts(c):
        return " ".join(f"{i * w / (len(c) - 1):.1f},{h / 2 - max(-7, min(7, v)) * (h / 2 - 8) / 7:.1f}" for i, v in enumerate(c))
    lines = "".join(
        f"<line x1='{w * i / len(labels):.1f}' y1='0' x2='{w * i / len(labels):.1f}' y2='{h}' stroke='#EEF1EE'/>"
        for i in range(1, len(labels))
    )
    lab = "".join(
        f"<div style='flex:1;text-align:center;font-size:12px;color:#56645B'>{x}</div>" for x in labels
    )
    return (
        f"<svg width='100%' viewBox='0 0 {w} {h}' role='img' aria-label='원어민과 내 목소리 높낮이 비교 그래프'>"
        f"<rect x='0' y='0' width='{w}' height='{h}' rx='10' fill='#FFFFFF'/>{lines}"
        f"<polyline points='{pts(nat)}' fill='none' stroke='#1F7A4D' stroke-width='4' stroke-linecap='round' stroke-linejoin='round'/>"
        + (f"<polyline points='{pts(mine)}' fill='none' stroke='#E07A1F' stroke-width='3' stroke-dasharray='6 5' stroke-linecap='round'/>" if mine is not None else "")
        + f"</svg><div style='display:flex'>{lab}</div>"
    )
