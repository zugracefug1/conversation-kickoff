# 회화 킥오프 3년 과정 자료 검사기 v1.0.0 (2026-12-19)
# 사용: python3 -I check.py [lang] [stage]  (생략하면 전체)
import json, sys, os
BASE = os.path.dirname(os.path.abspath(__file__))
TURNS = {1: (2, 3), 2: (3, 4), 3: (4, 4), 4: (4, 5), 5: (5, 6), 6: (6, 6)}
syl = json.load(open(os.path.join(BASE, "syllabus.json")))
langs = [sys.argv[1]] if len(sys.argv) > 1 else ["ja", "es", "zh", "en"]
stages = [int(sys.argv[2])] if len(sys.argv) > 2 else [1, 2, 3, 4, 5, 6]
bad = 0
for lang in langs:
    for st in stages:
        weeks = []
        for part in (1, 2):
            f = os.path.join(BASE, lang, f"s{st}_{part}.json")
            if not os.path.exists(f):
                print(f"없음 {f}"); bad += 1; continue
            try:
                d = json.load(open(f, encoding="utf-8"))
            except Exception as e:
                print(f"JSON 오류 {f}: {e}"); bad += 1; continue
            weeks += d.get("weeks", [])
        if len(weeks) != 26:
            print(f"{lang} s{st}: 주 {len(weeks)}개 (26개여야 함)"); bad += 1
        lo, hi = TURNS[st]
        for wk in weeks:
            sc = wk.get("scenes", [])
            if len(sc) != 5:
                print(f"{lang} s{st} w{wk.get('w')}: 장면 {len(sc)}개"); bad += 1
            for i, s in enumerate(sc):
                tag = f"{lang} s{st} w{wk.get('w')} #{i+1}"
                for k in ("title", "sit", "turns"):
                    if not s.get(k):
                        print(f"{tag}: {k} 없음"); bad += 1
                turns = s.get("turns", [])
                if not (lo - 1 <= len(turns) <= hi + 1):
                    print(f"{tag}: 턴 {len(turns)}개 (권장 {lo}~{hi})")
                if not any(t.get("s") == "me" for t in turns):
                    print(f"{tag}: me 턴 없음"); bad += 1
                for t in turns:
                    if t.get("s") not in ("me", "them") or not t.get("t") or not t.get("m"):
                        print(f"{tag}: 턴 모양 오류 {t}"); bad += 1
                    if lang != "zh" and not t.get("p"):
                        print(f"{tag}: 발음 없음 {t.get('t')}"); bad += 1
                    if t.get("s") == "me":
                        x = t.get("x", [])
                        if len(x) != 2 or any(len(o) != 3 or not o[0] for o in x):
                            print(f"{tag}: 오답 x 오류"); bad += 1
print("검사 끝, 문제", bad, "개")
