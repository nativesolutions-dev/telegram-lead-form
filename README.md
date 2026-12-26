# Contact form to Telegram

A minimal contact form that sends every request straight to your Telegram, so you see new clients in seconds instead of checking email. One HTML page and a tiny Python server, with spam protection that does not annoy real visitors.

Made by [Native Solutions](https://nativesolutions.dev/). We use the same idea on client websites: see [website development](https://nativesolutions.dev/rozrobka-saitiv/) and [landing pages](https://nativesolutions.dev/lending/).

## Features

- Requests arrive in a Telegram chat or group, formatted and HTML-escaped
- Honeypot field against bots, no CAPTCHA for people
- Simple per-IP rate limit
- Works behind any reverse proxy; the form is plain HTML you can drop into an existing site

## Quick start

1. Create a bot with [@BotFather](https://t.me/BotFather), send it any message, and find your chat id with [@userinfobot](https://t.me/userinfobot).
2. Copy `.env.example` to `.env` and fill it in.
3. Run:

```bash
pip install -r requirements.txt
export $(cat .env | xargs)
uvicorn server:app --port 8000
```

Open http://localhost:8000 and send a test request.

To use the form on your own site, copy the `<form>` and `<script>` from `index.html` and point `fetch('/lead')` at your server.

## Tests

```bash
pip install pytest
pytest
```

---

### Українською

Проста форма заявки, яка надсилає кожне звернення одразу вам у Telegram. Одна HTML-сторінка і невеликий сервер на Python, із захистом від спаму без капчі. Підходить для лендингу чи сайту-візитки.

## License

MIT
