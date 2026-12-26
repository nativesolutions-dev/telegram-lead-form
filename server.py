import os
import time
from collections import defaultdict, deque
from html import escape

import httpx
from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, JSONResponse

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")
LIMIT = int(os.getenv("RATE_LIMIT_PER_HOUR", "5"))

app = FastAPI()
_hits: dict[str, deque] = defaultdict(deque)


def allowed(ip: str, now: float) -> bool:
    q = _hits[ip]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= LIMIT:
        return False
    q.append(now)
    return True


async def send_to_telegram(text: str) -> bool:
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                              data={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"})
    return r.status_code == 200


@app.get("/")
async def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "index.html"))


@app.post("/lead")
async def lead(request: Request, name: str = Form(""), contact: str = Form(""), message: str = Form(""),
               website: str = Form("")):
    if website:  # honeypot: real visitors never see this field
        return JSONResponse({"ok": True})
    name, contact, message = name.strip()[:100], contact.strip()[:100], message.strip()[:2000]
    if not contact:
        return JSONResponse({"ok": False, "error": "contact"}, status_code=400)
    ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "").split(",")[0].strip()
    if not allowed(ip, time.time()):
        return JSONResponse({"ok": False, "error": "rate"}, status_code=429)
    text = f"<b>New request</b>\nName: {escape(name) or '-'}\nContact: {escape(contact)}\n\n{escape(message)}"
    ok = await send_to_telegram(text)
    return JSONResponse({"ok": ok}, status_code=200 if ok else 502)
