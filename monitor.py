import hashlib, json, os, re, sys, urllib.parse, urllib.request

from common import notify as tg, subscribers
subscribers()
STATE = "state.json"

SOURCES = {
    "entradas.com": "https://www.entradas.com/event/max-korzh-barcelona-rcde-stadium-22492415/",
    "La Ganzúa": "https://www.laganzua.net/conciertos/max-korzh-cornella-1018723",
}
BUY = re.compile(r"comprar entradas|comprar|buy tickets|añadir al carrito|seleccionar entradas|elegir entradas|a la venta ya", re.I)
NO = re.compile(r"agotad|sold out|próximamente|proximamente|no disponible|pr[oó]ximamente a la venta|coming soon", re.I)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh) AppleWebKit/605.1.15 Safari/605.1.15", "Accept-Language": "es,en;q=0.8"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    html = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))

def main():
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    first = not state
    for name, url in SOURCES.items():
        try:
            text = fetch(url)
        except Exception as e:
            status = f"error:{type(e).__name__}"
            if state.get(name, {}).get("status") != status and not first:
                tg(f"⚠️ Мониторинг Коржа: {name} недоступен ({e})")
            state[name] = {"status": status, "hash": ""}
            continue
        buy, no = bool(BUY.search(text)), bool(NO.search(text))
        status = "ON_SALE" if buy and not no else "NOT_YET"
        h = hashlib.md5(text.encode()).hexdigest()
        prev = state.get(name, {})
        if first:
            tg(f"✅ Мониторинг Коржа запущен.\n{name}: статус «{status}», страница доступна ({len(text)} симв.).\n{url}")
        elif status == "ON_SALE" and prev.get("status") != "ON_SALE":
            tg(f"🎫 ПОХОЖЕ, БИЛЕТЫ НА КОРЖА ПОЯВИЛИСЬ!\n{name}\n{url}")
        elif prev.get("status", "").startswith("error") and not status.startswith("error"):
            tg(f"ℹ️ {name} снова доступен, статус «{status}»")
        state[name] = {"status": status, "hash": h}
    json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)

main()
