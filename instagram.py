import os, time, requests

def publish_reel(caption: str):
    token=os.getenv("META_ACCESS_TOKEN","").strip()
    user=os.getenv("META_IG_USER_ID","").strip()
    video_url=os.getenv("PUBLIC_VIDEO_URL","").strip()
    if not all([token,user,video_url]):
        return {"ok":False,"reason":"Instagram requires META_ACCESS_TOKEN, META_IG_USER_ID and public HTTPS PUBLIC_VIDEO_URL"}
    try:
        r=requests.post(f"https://graph.facebook.com/v21.0/{user}/media",
            data={"media_type":"REELS","video_url":video_url,"caption":caption,"access_token":token},timeout=60)
        r.raise_for_status()
        creation_id=r.json()["id"]
        # Instagram processes media asynchronously.
        for _ in range(12):
            time.sleep(10)
            s=requests.get(f"https://graph.facebook.com/v21.0/{creation_id}",
                params={"fields":"status_code","access_token":token},timeout=30)
            s.raise_for_status()
            if s.json().get("status_code")=="FINISHED":
                break
        p=requests.post(f"https://graph.facebook.com/v21.0/{user}/media_publish",
            data={"creation_id":creation_id,"access_token":token},timeout=60)
        p.raise_for_status()
        return {"ok":True,"id":p.json().get("id")}
    except Exception as e:
        return {"ok":False,"reason":str(e)}
