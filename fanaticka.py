import json, os, urllib.parse, urllib.request
from playwright.sync_api import sync_playwright

from common import notify as tg, subscribers
subscribers()
URL = "https://fanaticka.eu/book/maxkorzh_barcelona"
WATCH = {"golden_circle": "Golden Circle", "general_admission": "General Admission (танцпол)"}
STATE = "fan_state.json"

state = json.load(open(STATE)) if os.path.exists(STATE) else {}
first = not state
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(user_agent="Mozilla/5.0 (Macintosh) AppleWebKit/605.1.15 Safari/605.1.15")
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_selector("path.sector", timeout=30000)
    ids = page.eval_on_selector_all("path.sector", "els=>els.map(e=>e.id)")
    avail = page.eval_on_selector_all("path.sector.available", "els=>els.map(e=>e.id)")
    total = page.eval_on_selector_all("path.sector", "els=>els.length")
    b.close()

now = {k: (k in avail) for k in WATCH}
# Stage на карте пока не сектор (нет id/класса): следим, не появится ли новый сектор
KNOWN = set(json.load(open(STATE)).get("_ids", [])) if os.path.exists(STATE) else set()
if KNOWN and set(ids) - KNOWN:
    tg(f"🎤 Fanaticka: на карте появились новые сектора {sorted(set(ids) - KNOWN)} (возможно Stage)!\n{URL}")
for k, name in WATCH.items():
    if now[k] and not state.get(k):
        tg(f"🎫 КОРЖ БАРСЕЛОНА: появился сектор {name}!\n{URL}")
if first:
    tg(f"✅ Fanaticka подключена. Секторов на карте: {total}, доступных: {len(avail)}.\n"
       + "\n".join(f"{n}: {'ДОСТУПЕН' if now[k] else 'пока нет'}" for k, n in WATCH.items()))
now["_ids"] = sorted(ids)
json.dump(now, open(STATE, "w"))
