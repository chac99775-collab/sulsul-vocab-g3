# -*- coding: utf-8 -*-
"""초3 핵심 어휘 60일 완성 · 복습 퀴즈 — 독립 웹페이지(GitHub Pages) 생성기.

`vocab_book_g3/book_data.py`의 확정 데이터(DAY 60일 · 300항목/낱말 304개 ·
비슷/반대 배지 · 4지선다 2 + O/X 1 = 180문항)를 읽어
`web_vocab_g3/web_src.html` 템플릿에 심고 `web_vocab_g3/index.html`로 내보낸다.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "vocab_book_g3"))

import book_data  # noqa: E402

DAYS = book_data.DAYS

# 홈 하단 2단 링크 주소. KMONG_URL 은 승인 후 주소를 채우면 구매 버튼이 자동으로 표시된다(빈 값이면 숨김).
BLOG_URL = "https://blog.naver.com/narcoticsh"
BLOG_LABEL = "📖 PDF 학습 자료실"
VIDEO_URL = "https://www.youtube.com/@sulsul_hanja"
VIDEO_LABEL = "▶ 영상 보기"
KMONG_URL = "https://kmong.com/@술술풀리는한자"
KMONG_LABEL = "🛒 PDF 교재 구매"

PART_META = {
    1: {"title": "감정 · 태도", "range": "Day 01–15"},
    2: {"title": "행동 · 상황", "range": "Day 16–30"},
    3: {"title": "기초 한자어", "range": "Day 31–45"},
    4: {"title": "헷갈리는 말 · 관용 · 속담", "range": "Day 46–60"},
}


def _parts(day):
    """Day 낱말의 개별 표기와 항목 인덱스: [(idx, '표기'), ...]"""
    out = []
    for i, w in enumerate(day["words"]):
        s = w["word"]
        if " ↔ " in s:
            out += [(i, p.strip()) for p in s.split(" ↔ ")]
        elif " / " in s:
            out += [(i, p.strip()) for p in s.split(" / ")]
        else:
            out.append((i, s))
    return out


def _exact_part_index(day, text):
    for i, p in _parts(day):
        if p == text:
            return i
    return -1


def _mentioned_index(day, stem):
    """지문에 나오는 낱말 항목을 찾는다 (긴 표기 우선, 먼저 나오는 순)."""
    hits = []
    for i, p in _parts(day):
        pos = stem.find(p)
        if pos >= 0:
            hits.append((pos, -len(p), i))
    if hits:
        hits.sort()
        return hits[0][2]
    return 0


def _ox_word_index(day, stem):
    """O/X 문항이 겨냥한 낱말 항목. 초3은 「‘낱말’은/는 … (O/X)」 꼴이 표준이다."""
    m = re.search(r"→\s*(.+?)\s*\(O/X\)\s*$", stem)
    if m:
        idx = _exact_part_index(day, m.group(1).strip())
        if idx >= 0:
            return idx
    m = re.match(r"^\s*‘(.+?)’", stem)
    if m:
        idx = _exact_part_index(day, m.group(1).strip())
        if idx >= 0:
            return idx
    return _mentioned_index(day, stem)


def _quote_fix_index(day, stem):
    """‘뜻풀이’ → 낱말 (O/X)에서 그 뜻풀이의 원래 낱말 항목 (없으면 -1)."""
    m = re.match(r"^\s*‘(.+?)’", stem)
    if not m:
        return -1
    quote = m.group(1).strip().rstrip(".")
    for i, w in enumerate(day["words"]):
        mean = w["mean"].strip().rstrip(".")
        if mean == quote:
            return i
        for piece in mean.split("/"):
            piece = piece.strip()
            if "=" in piece:
                left, right = piece.split("=", 1)
                if right.strip().rstrip(".") == quote:
                    return i
    return -1


def slim():
    out = []
    for d in DAYS:
        words = []
        for w in d["words"]:
            item = {"w": w["word"], "m": w["mean"], "e": w["ex"]}
            if w.get("hanja"):
                item["h"] = w["hanja"]
            if w.get("hint"):
                item["n"] = w["hint"]
            if w.get("tag"):
                item["tag"] = [w["tag"]["kind"], w["tag"]["word"]]
            words.append(item)

        quiz = []
        for q in d["quiz"]:
            if q["type"] == "mc":
                base = q["bases"][q["ans"] - 1]
                wi = _exact_part_index(d, base)
                assert wi >= 0, (d["day"], base)
                assert q["choices"][q["ans"] - 1] == q["ans_form"]
                quiz.append({
                    "k": "mc", "s": q["q"], "o": q["choices"], "a": q["ans"] - 1,
                    "b": base, "wi": wi,
                })
            else:
                stem = q["q"]
                wi = _ox_word_index(d, stem)
                fx = _quote_fix_index(d, stem)
                if q["ans"] == "O" and fx != wi:
                    fx = -1
                quiz.append({
                    "k": "ox", "s": stem, "a": 0 if q["ans"] == "O" else 1,
                    "wi": wi, "fx": fx,
                })
        out.append({
            "day": d["day"], "part": d["part"], "theme": d["theme"],
            "words": words, "q": quiz, "tip": d["tip"],
        })
    return out


def check(data):
    assert len(data) == 60
    n_words = n_q = n_tag = 0
    mc = ox = 0
    for i, d in enumerate(data, 1):
        assert d["day"] == i and d["part"] == (1 if i <= 15 else 2 if i <= 30 else 3 if i <= 45 else 4)
        assert len(d["words"]) == 5 and len(d["q"]) == 3
        n_words += len(d["words"])
        for w in d["words"]:
            assert w["w"] and w["m"] and w["e"]
            if "tag" in w:
                n_tag += 1
                assert w["tag"][0] in ("비슷", "반대") and w["tag"][1]
        for q in d["q"]:
            n_q += 1
            assert 0 <= q["wi"] <= 4, (i, q)
            if q["k"] == "mc":
                mc += 1
                assert len(q["o"]) == 4 and len(set(q["o"])) == 4 and 0 <= q["a"] <= 3
                assert q["b"]
            else:
                ox += 1
                assert q["a"] in (0, 1) and -1 <= q["fx"] <= 4
            assert "겨울방학" not in q["s"]
        assert "겨울방학" not in d["tip"] and "겨울방학" not in d["theme"]
    assert n_words == 300 and n_q == 180 and mc == 120 and ox == 60
    assert n_tag == 286, n_tag   # 초3: 비슷 274 + 반대 12
    print(f"OK: days=60 items={n_words} quiz={n_q} (mc={mc}, ox={ox}) tags={n_tag}")
    return n_words, n_q


def main():
    book_data.validate(verbose=False)
    data = slim()
    check(data)

    days_json = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    parts_json = json.dumps(PART_META, ensure_ascii=False, separators=(",", ":"))
    days_json = days_json.replace("</", "<\\/")

    src_path = os.path.join(HERE, "web_src.html")
    with open(src_path, "r", encoding="utf-8") as f:
        html = f.read()
    assert "__DAYS_JSON__" in html and "__PARTS_JSON__" in html
    assert html.count("__BLOG_URL__") == 1, html.count("__BLOG_URL__")
    assert html.count("__VIDEO_URL__") == 1, html.count("__VIDEO_URL__")
    assert html.count("__KMONG_URL__") == 1, html.count("__KMONG_URL__")
    html = (html.replace("__DAYS_JSON__", days_json).replace("__PARTS_JSON__", parts_json)
                .replace("__BLOG_URL__", BLOG_URL)
                .replace("__VIDEO_URL__", VIDEO_URL)
                .replace("__KMONG_URL__", KMONG_URL))

    assert "겨울방학" not in html
    assert "__BLOG_URL__" not in html and "__VIDEO_URL__" not in html and "__KMONG_URL__" not in html
    # 외부 링크/리소스는 홈 하단 2단 링크(블로그·유튜브·크몽)만 허용한다.
    ext = re.findall(r'(?:src|href)\s*=\s*["\']((?:https?:)?//[^"\']*)["\']', html)
    bad = [u for u in ext if u not in (BLOG_URL, VIDEO_URL, KMONG_URL)]
    assert not bad, bad
    assert html.count(BLOG_URL) == 1, html.count(BLOG_URL)
    assert html.count(VIDEO_URL) == 1, html.count(VIDEO_URL)
    assert BLOG_LABEL in html and VIDEO_LABEL in html and KMONG_LABEL in html
    assert ("href=\"' + BLOG_URL + '\" target=\"_blank\" rel=\"noopener noreferrer\">" + BLOG_LABEL) in html
    assert ("href=\"' + VIDEO_URL + '\" target=\"_blank\" rel=\"noopener noreferrer\">" + VIDEO_LABEL) in html
    assert ("id=\"kmong-link\"" in html) and ('rel=\"noopener noreferrer\">' + KMONG_LABEL) in html
    assert ("const BLOG_URL = '" + BLOG_URL + "';") in html
    assert ("const VIDEO_URL = '" + VIDEO_URL + "';") in html
    assert ("const KMONG_URL = '" + KMONG_URL + "';") in html

    out_path = os.path.join(HERE, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out_path} ({os.path.getsize(out_path) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
