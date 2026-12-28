import os, time, requests

IG_USER_ID = os.environ["IG_USER_ID"]
IG_TOKEN = os.environ["IG_ACCESS_TOKEN"]
GRAPH = "https://graph.facebook.com/v21.0"

def post_reel(video_url, caption):
    r = requests.post(f"{GRAPH}/{IG_USER_ID}/media", data={
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "access_token": IG_TOKEN,
    })
    r.raise_for_status()
    container = r.json()["id"]
    for _ in range(40):
        s = requests.get(f"{GRAPH}/{container}", params={
            "fields": "status_code", "access_token": IG_TOKEN}).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") == "ERROR":
            raise RuntimeError(s)
        time.sleep(5)
    p = requests.post(f"{GRAPH}/{IG_USER_ID}/media_publish", data={
        "creation_id": container, "access_token": IG_TOKEN})
    p.raise_for_status()
    return p.json()
