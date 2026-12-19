import json, os
from app.scripts import make_script
from app.scoring import score_hook, score_cta
from app.trends import find_topic
from app.video import create_video
from app.config import OUTPUT_DIR, LANGUAGES, PUBLISH_MODE
from app.publishers.youtube import upload as youtube_upload
from app.publishers.instagram import publish_reel

def process_language(lang: str) -> dict:
    topic = find_topic(lang)
    script = make_script(lang, topic)
    hook = score_hook(script.get("hook", script["title"]), lang)
    cta = score_cta(script.get("cta", ""), lang)
    video, srt = create_video(script, lang, OUTPUT_DIR)
    item = {"language": lang, "ok": True, "script": script, "hook_analysis": hook,
            "cta_analysis": cta, "video": video, "subtitles": srt,
            "youtube": {"ok": False, "reason": "draft mode"},
            "instagram": {"ok": False, "reason": "draft mode"}}
    if PUBLISH_MODE == "publish":
        item["youtube"] = youtube_upload(video, script["title"], script.get("cta", ""))
        # Instagram needs a public HTTPS URL of THIS video. A generic env var
        # would republish the same file every run, so it is skipped here.
        item["instagram"] = {"ok": False,
                             "reason": "Instagram: yaratilgan video uchun ommaviy URL hosting kerak (README'ga qarang)"}
    return item

def run():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    report = []
    for lang in LANGUAGES:
        # One language failing must not stop the others or lose the report.
        try:
            report.append(process_language(lang))
        except Exception as e:
            print(f"[{lang}] xato: {e}")
            report.append({"language": lang, "ok": False, "error": str(e)})
    with open(os.path.join(OUTPUT_DIR, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
