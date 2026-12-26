import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi.testclient import TestClient
import server

client = TestClient(server.app)


def setup_function():
    server._hits.clear()
    server.sent = []

    async def fake(text):
        server.sent.append(text)
        return True
    server.send_to_telegram = fake


def test_lead_is_sent_and_escaped():
    r = client.post("/lead", data={"name": "<b>Olha</b>", "contact": "+380", "message": "Need a site"})
    assert r.status_code == 200 and r.json() == {"ok": True}
    assert "&lt;b&gt;Olha&lt;/b&gt;" in server.sent[0] and "Need a site" in server.sent[0]


def test_honeypot_is_ignored_silently():
    r = client.post("/lead", data={"contact": "x", "website": "spam.com"})
    assert r.json() == {"ok": True} and server.sent == []


def test_contact_required_and_rate_limit():
    assert client.post("/lead", data={"name": "a"}).status_code == 400
    codes = [client.post("/lead", data={"contact": "c"}).status_code for _ in range(server.LIMIT + 1)]
    assert codes[-1] == 429 and codes[:-1] == [200] * server.LIMIT
