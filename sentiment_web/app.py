# -*- coding: utf-8 -*-
"""한국어 문장·유튜브 댓글 감성 분류 웹앱 (Hugging Face Transformers)."""

import os
import re

from flask import Flask, jsonify, render_template, request
from transformers import pipeline
from youtube_comment_downloader import YoutubeCommentDownloader

os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

MODEL_ID = "matthewburke/korean_sentiment"

LABEL_KO = {
    "LABEL_0": "부정",
    "LABEL_1": "긍정",
}

# 댓글 수가 많으면 CPU에서 시간이 오래 걸리므로 상한을 둡니다.
MAX_YT_COMMENTS = 200
DEFAULT_YT_COMMENTS = 50

_classifier = None


def get_classifier():
    global _classifier
    if _classifier is None:
        _classifier = pipeline(
            "text-classification",
            model=MODEL_ID,
            tokenizer=MODEL_ID,
        )
    return _classifier


def looks_like_youtube_url(url: str) -> bool:
    u = url.strip().lower()
    return bool(
        re.search(
            r"(youtube\.com/(watch\?|shorts/)|youtu\.be/)",
            u,
        )
    )


def fetch_youtube_comments(url: str, limit: int) -> list[dict]:
    """인기순으로 댓글을 가져옵니다. 댓글이 막힌 영상이면 빈 리스트가 될 수 있습니다."""
    downloader = YoutubeCommentDownloader()
    out: list[dict] = []
    limit = max(1, min(limit, MAX_YT_COMMENTS))
    for c in downloader.get_comments_from_url(url.strip(), sort_by=0):
        text = (c.get("text") or "").strip()
        if not text:
            continue
        out.append(
            {
                "text": text,
                "author": (c.get("author") or "")[:80],
            }
        )
        if len(out) >= limit:
            break
    return out


def classify_texts(texts: list[str]) -> list[dict]:
    """배치 감성 분류. 빈 입력은 건너뜁니다."""
    if not texts:
        return []
    clf = get_classifier()
    chunks: list[str] = [t[:512] for t in texts]
    raw = clf(chunks)
    results = []
    for item in raw:
        label = item["label"]
        results.append(
            {
                "sentiment": LABEL_KO.get(label, label),
                "score": float(item["score"]),
            }
        )
    return results


# 모델은 이유를 주지 않으므로, 키워드 단서 + 확신도로 ‘추정 이유’ 문장을 만듭니다.
_POS_TERMS: tuple[str, ...] = (
    "감사합니다",
    "고마워요",
    "고마워",
    "고맙",
    "감사해요",
    "수고하셨",
    "수고했",
    "최고예요",
    "최고",
    "완전 좋",
    "좋아요",
    "좋습니다",
    "좋다",
    "좋네",
    "좋았",
    "멋져",
    "멋지",
    "멋있",
    "대박",
    "재밌",
    "재미있",
    "재미",
    "웃겨",
    "웃기",
    "훌륭",
    "사랑해요",
    "사랑합",
    "사랑",
    "추천",
    "잘했",
    "잘한다",
    "화이팅",
    "파이팅",
    "행복",
    "힐링",
    "감동",
    "눈물",
    "최애",
    "인정",
    "공감",
    "명곡",
    "존경",
    "존잼",
    "꿀잼",
    "핵존잼",
    "쩐다",
    "짱",
    "예쁘",
    "귀엽",
    "good",
    "great",
    "love",
    "best",
    "nice",
    "ㅋㅋ",
    "ㅎㅎ",
)
_NEG_TERMS: tuple[str, ...] = (
    "별로예요",
    "별로",
    "최악",
    "노잼",
    "재미없",
    "재미 없",
    "실망",
    "화난",
    "화나",
    "짜증",
    "싫어",
    "싫다",
    "싫음",
    "미워",
    "구려",
    "ㅉㅉ",
    "비추천",
    "비추",
    "신고",
    "악플",
    "댓삭",
    "어이없",
    "헛소리",
    "거짓",
    "무례",
    "지루",
    "못생",
    "역겨",
    "더러",
    "싸움",
    "까세요",
    "까내",
    "악의",
    "욕했",
    "뭐 이런",
    "shit",
    "hate",
    "worst",
    "bad",
    "trash",
    "terrible",
)


def _find_terms(text: str, terms: tuple[str, ...]) -> list[str]:
    t = text.lower()
    found: list[str] = []
    seen: set[str] = set()
    for term in sorted(terms, key=len, reverse=True):
        low = term.lower()
        if low in t and low not in seen:
            found.append(term)
            seen.add(low)
    return found


def explain_sentiment(text: str, sentiment: str, score: float) -> str:
    pos_hits = _find_terms(text, _POS_TERMS)
    neg_hits = _find_terms(text, _NEG_TERMS)
    bits: list[str] = []
    pct = int(round(score * 100))

    def conf_word() -> str:
        if score >= 0.78:
            return "높음"
        if score >= 0.62:
            return "보통"
        return "낮음(애매)"

    if sentiment == "긍정":
        if pos_hits:
            bits.append("긍정으로 읽히는 단서: " + ", ".join(pos_hits[:6]) + ".")
        if neg_hits:
            bits.append(
                "같은 댓글에 부정적 표현도 있음: "
                + ", ".join(neg_hits[:5])
                + ". (비꼼·반어일 수 있음)"
            )
        if not pos_hits and not neg_hits:
            bits.append("눈에 띄는 감성 단어는 적고, 문맥 전체로 긍정으로 분류되었습니다.")
        bits.append(f"모델이 이 판별에 대해 약 {pct}% 확신({conf_word()}).")
        if score < 0.62:
            bits.append("확신이 낮아 참고용으로만 보는 것이 좋습니다.")
    else:
        if neg_hits:
            bits.append("부정으로 읽히는 단서: " + ", ".join(neg_hits[:6]) + ".")
        if pos_hits:
            bits.append("같은 댓글에 긍정 표현도 있음: " + ", ".join(pos_hits[:5]) + ".")
        if not pos_hits and not neg_hits:
            bits.append("직접적인 부정 단어는 적고, 문맥 전체로 부정으로 분류되었습니다.")
        bits.append(f"모델이 이 판별에 대해 약 {pct}% 확신({conf_word()}).")
        if score < 0.62:
            bits.append("확신이 낮아 참고용으로만 보는 것이 좋습니다.")

    return " ".join(bits)


def analyze_youtube(yt_url: str, limit: int) -> dict:
    """성공: ok, summary, rows, highlights / 실패: ok, error."""
    try:
        lim = int(limit)
    except (TypeError, ValueError):
        lim = DEFAULT_YT_COMMENTS
    lim = max(1, min(lim, MAX_YT_COMMENTS))
    url = (yt_url or "").strip()
    if not url:
        return {"ok": False, "error": "유튜브 주소를 입력해 주세요."}
    if not looks_like_youtube_url(url):
        return {
            "ok": False,
            "error": "유튜브 영상 주소 형식이 아닙니다. (watch, shorts, youtu.be)",
        }
    try:
        comments = fetch_youtube_comments(url, lim)
    except Exception as e:
        return {"ok": False, "error": f"댓글을 가져오지 못했습니다: {e!s}"}
    if not comments:
        return {
            "ok": False,
            "error": "가져온 댓글이 없습니다. 댓글이 꺼져 있거나, 영상·URL을 확인해 주세요.",
        }

    texts = [c["text"] for c in comments]
    preds = classify_texts(texts)
    rows: list[dict] = []
    uncertain = 0
    for c, p in zip(comments, preds):
        sc = float(p["score"])
        reason = explain_sentiment(c["text"], p["sentiment"], sc)
        rows.append(
            {
                "text": c["text"],
                "author": c["author"],
                "sentiment": p["sentiment"],
                "score": sc,
                "reason": reason,
            }
        )
        if sc < 0.62:
            uncertain += 1

    pos = sum(1 for r in rows if r["sentiment"] == "긍정")
    total = len(rows)
    neg = total - pos
    pos_rows = [r for r in rows if r["sentiment"] == "긍정"]
    neg_rows = [r for r in rows if r["sentiment"] == "부정"]
    pos_rows.sort(key=lambda x: x["score"], reverse=True)
    neg_rows.sort(key=lambda x: x["score"], reverse=True)

    return {
        "ok": True,
        "summary": {
            "total": total,
            "pos": pos,
            "neg": neg,
            "uncertain": uncertain,
            "pos_ratio": pos / total if total else 0.0,
            "neg_ratio": neg / total if total else 0.0,
            "uncertain_ratio": uncertain / total if total else 0.0,
        },
        "rows": rows,
        "highlights": {"pos": pos_rows[:5], "neg": neg_rows[:5]},
    }


# __main__ 으로 실행할 때 Flask 가 작업 폴더(cwd)를 루트로 잡아 templates 를 못 찾는 문제를 막기 위해 절대 경로 사용
_APP_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(_APP_DIR, "templates"),
    static_folder=os.path.join(_APP_DIR, "static"),
)
UI_VERSION = "7"
# 예전 서버가 5001 을 붙잡고 있으면 화면이 안 바뀐 것처럼 보입니다. 기본 포트는 8899 입니다.
DEFAULT_PORT = 8899


@app.after_request
def _no_store_html(response):
    response.headers["X-Sentiment-UI"] = UI_VERSION
    if request.path in ("/", "/youtube", "/api/youtube/analyze"):
        response.headers["Cache-Control"] = "no-store, max-age=0"
    return response


@app.get("/__health")
def health():
    """브라우저/다른 PC에서 이 주소를 열어 최신 서버인지 확인할 수 있습니다."""
    return (
        f"ok ui=v{UI_VERSION} port={DEFAULT_PORT} dir={_APP_DIR}\n"
        "이 줄이 보이면 지금 실행 중인 app.py 가 맞습니다.\n",
        200,
        {"Content-Type": "text/plain; charset=utf-8"},
    )


@app.route("/", methods=["GET", "POST"])
def index():
    text = ""
    result = None
    if request.method == "POST":
        text = (request.form.get("text") or "").strip()
        if text:
            out = get_classifier()(text[:512])[0]
            label = out["label"]
            sentiment = LABEL_KO.get(label, label)
            result = {"sentiment": sentiment, "score": float(out["score"])}
    return render_template(
        "index.html",
        text=text,
        result=result,
        model_id=MODEL_ID,
    )


@app.get("/youtube")
def youtube():
    return render_template(
        "youtube.html",
        model_id=MODEL_ID,
        max_comments=MAX_YT_COMMENTS,
        default_limit=DEFAULT_YT_COMMENTS,
    )


@app.post("/api/youtube/analyze")
def api_youtube_analyze():
    data = request.get_json(silent=True) or {}
    yt_url = (data.get("yt_url") or "").strip()
    try:
        limit = int(data.get("limit") or DEFAULT_YT_COMMENTS)
    except (TypeError, ValueError):
        limit = DEFAULT_YT_COMMENTS
    out = analyze_youtube(yt_url, limit)
    if not out["ok"]:
        return jsonify(out), 400
    return jsonify(out)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", str(DEFAULT_PORT)))
    host = os.environ.get("HOST", "0.0.0.0")
    url = f"http://127.0.0.1:{port}"
    print("=" * 62)
    print(f"  감성 웹 UI v{UI_VERSION}  |  앱 폴더:")
    print(f"  {_APP_DIR}")
    print(f"  주소는 반드시 아래로 열기 (5001 은 예전 서버일 수 있음):")
    print(f"  {url}")
    print(f"  확인: {url}/__health")
    print("=" * 62)

    def _open_browser():
        import time
        import webbrowser

        time.sleep(1.2)
        try:
            webbrowser.open(url)
        except Exception:
            pass

    import threading

    threading.Thread(target=_open_browser, daemon=True).start()
    app.run(host=host, port=port, debug=False, threaded=True)
