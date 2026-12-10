import json, os, urllib.parse, urllib.request

TOKEN, OWNER = os.environ["TG_TOKEN"], os.environ["TG_CHAT_ID"]
SUBS = "subs/subscribers.json"
os.makedirs("subs", exist_ok=True)

def _api(method, **params):
    data = urllib.parse.urlencode(params).encode()
    return json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/{method}", data, timeout=20))

def subscribers():
    subs = json.load(open(SUBS)) if os.path.exists(SUBS) else [OWNER]
    for x in os.environ.get("TG_EXTRA_CHATS", "").split(","):
        if x.strip() and x.strip() not in subs:
            subs.append(x.strip())
    try:
        for u in _api("getUpdates")["result"]:
            m = u.get("message") or {}
            cid = str(m.get("chat", {}).get("id", ""))
            if cid and (m.get("text") or "").startswith("/start") and cid not in subs:
                subs.append(cid)
                _api("sendMessage", chat_id=cid, text="✅ Подписка оформлена: пришлю сообщение, когда появятся билеты на Коржа в Барселоне.")
    except Exception as e:
        print("getUpdates failed:", e)
    json.dump(subs, open(SUBS, "w"))
    return subs

def notify(text):
    for cid in subscribers():
        try:
            _api("sendMessage", chat_id=cid, text=text, disable_web_page_preview="true")
        except Exception as e:
            print("send failed", cid, e)
