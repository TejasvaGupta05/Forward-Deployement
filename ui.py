from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import HTMLResponse, Response
import httpx


LOCAL_API_URL = "http://127.0.0.1:8000/api/chat"

app = FastAPI(title="TOMATO Chat")

CHAT_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f7f7f5">
  <title>TOMATO | Food Delivery Support</title>
  <style>
    :root {
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: #242522;
      background: #f7f7f5;
      font-synthesis: none;
      text-rendering: optimizeLegibility;
      --tomato: #e84c3d;
      --tomato-dark: #d83c30;
      --muted: #777a75;
      --line: #e9e9e5;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      min-height: 100dvh;
      background:
        radial-gradient(ellipse at 50% 0%, rgba(255, 255, 255, .95), transparent 58%),
        #f7f7f5;
    }

    button, textarea { font: inherit; }

    .app {
      width: min(100%, 900px);
      height: 100vh;
      height: 100dvh;
      min-height: 0;
      margin: 0 auto;
      padding: 24px 28px 20px;
      display: flex;
      flex-direction: column;
    }

    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 2px 2px 20px;
      border-bottom: 1px solid var(--line);
    }

    .brand { display: flex; align-items: center; gap: 12px; }

    .brand-mark {
      width: 42px;
      height: 42px;
      display: grid;
      place-items: center;
      border-radius: 14px;
      color: white;
      background: linear-gradient(145deg, #f06450, #df3f35);
      box-shadow: 0 5px 14px rgba(220, 65, 53, .2);
    }

    .brand-mark svg { width: 23px; height: 23px; }
    .brand-name { margin: 0; font-size: 16px; font-weight: 750; letter-spacing: .11em; }
    .brand-caption { margin: 3px 0 0; color: var(--muted); font-size: 12px; }

    .status {
      display: flex;
      align-items: center;
      gap: 7px;
      padding: 7px 11px;
      border: 1px solid #e8eee8;
      border-radius: 999px;
      background: rgba(255, 255, 255, .75);
      color: #656b64;
      font-size: 12px;
    }

    .status-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #48ad73;
      box-shadow: 0 0 0 3px rgba(72, 173, 115, .12);
    }

    .conversation {
      flex: 1;
      min-height: 0;
      overflow-y: auto;
      padding: 28px 4px 20px;
      scroll-behavior: smooth;
      scrollbar-color: #d8d8d2 transparent;
      scrollbar-width: thin;
    }

    .welcome {
      min-height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 16px 0 40px;
      text-align: center;
      animation: rise-in .45s ease both;
    }

    .welcome-icon {
      width: 62px;
      height: 62px;
      display: grid;
      place-items: center;
      margin-bottom: 20px;
      border: 1px solid #f3d9d4;
      border-radius: 21px;
      color: var(--tomato);
      background: #fff5f2;
    }

    .welcome-icon svg { width: 30px; height: 30px; }
    .welcome h1 { margin: 0; font-size: clamp(24px, 4vw, 32px); letter-spacing: -.04em; }
    .welcome p { max-width: 380px; margin: 10px 0 24px; color: var(--muted); line-height: 1.65; }

    .suggestions {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 9px;
    }

    .suggestion {
      padding: 10px 14px;
      border: 1px solid #e7e7e2;
      border-radius: 999px;
      color: #4a4b47;
      background: rgba(255, 255, 255, .8);
      cursor: pointer;
      transition: border-color .18s ease, color .18s ease, transform .18s ease, box-shadow .18s ease;
    }

    .suggestion:hover {
      transform: translateY(-2px);
      border-color: #edaaa1;
      color: var(--tomato-dark);
      box-shadow: 0 5px 14px rgba(35, 30, 25, .06);
    }

    .message {
      display: flex;
      align-items: flex-start;
      gap: 11px;
      margin: 0 auto 22px;
      max-width: 690px;
      animation: rise-in .25s ease both;
    }

    .message.user { flex-direction: row-reverse; }

    .avatar {
      flex: 0 0 32px;
      width: 32px;
      height: 32px;
      display: grid;
      place-items: center;
      border-radius: 11px;
      color: var(--tomato);
      background: #fff0ed;
      font-size: 11px;
      font-weight: 750;
    }

    .message.user .avatar {
      border-radius: 50%;
      color: #62645e;
      background: #eaeae5;
    }

    .bubble {
      max-width: min(78%, 560px);
      padding: 12px 15px;
      border: 1px solid #e9e9e5;
      border-radius: 4px 17px 17px 17px;
      background: rgba(255, 255, 255, .88);
      box-shadow: 0 3px 10px rgba(30, 30, 20, .025);
      color: #3c3d39;
      line-height: 1.6;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
    }

    .message.user .bubble {
      border-color: transparent;
      border-radius: 17px 4px 17px 17px;
      color: white;
      background: var(--tomato);
      box-shadow: 0 5px 14px rgba(220, 65, 53, .15);
    }

    .message.error .bubble {
      border-color: #f2d4cf;
      color: #9e382f;
      background: #fff5f2;
    }

    .typing {
      display: flex;
      align-items: center;
      gap: 5px;
      min-height: 43px;
      padding: 0 14px;
    }

    .typing span {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: #a4a59e;
      animation: pulse 1s ease-in-out infinite;
    }

    .typing span:nth-child(2) { animation-delay: .14s; }
    .typing span:nth-child(3) { animation-delay: .28s; }

    .composer-wrap { padding-top: 12px; border-top: 1px solid var(--line); }

    .composer {
      display: flex;
      align-items: flex-end;
      gap: 10px;
      padding: 9px 9px 9px 16px;
      border: 1px solid #e4e4df;
      border-radius: 19px;
      background: #fff;
      box-shadow: 0 8px 26px rgba(38, 38, 30, .055);
      transition: border-color .2s ease, box-shadow .2s ease;
    }

    .composer:focus-within {
      border-color: #eaa198;
      box-shadow: 0 0 0 4px rgba(232, 76, 61, .08), 0 8px 26px rgba(38, 38, 30, .055);
    }

    .composer textarea {
      flex: 1;
      min-width: 0;
      max-height: 140px;
      padding: 8px 0;
      resize: none;
      border: 0;
      outline: 0;
      color: #292a27;
      background: transparent;
      line-height: 1.5;
    }

    .composer textarea::placeholder { color: #a0a19b; }

    .send {
      flex: 0 0 42px;
      width: 42px;
      height: 42px;
      display: grid;
      place-items: center;
      border: 0;
      border-radius: 13px;
      color: white;
      background: var(--tomato);
      cursor: pointer;
      box-shadow: 0 4px 10px rgba(220, 65, 53, .18);
      transition: background .18s ease, transform .18s ease, opacity .18s ease;
    }

    .send:hover:not(:disabled) { transform: translateY(-1px); background: var(--tomato-dark); }
    .send:disabled { cursor: not-allowed; opacity: .48; box-shadow: none; }
    .send svg { width: 19px; height: 19px; }

    .hint { margin: 9px 0 0; color: #92938d; text-align: center; font-size: 11px; }

    @keyframes rise-in {
      from { opacity: 0; transform: translateY(7px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes pulse {
      0%, 60%, 100% { opacity: .4; transform: translateY(0); }
      30% { opacity: 1; transform: translateY(-3px); }
    }

    @media (max-width: 600px) {
      .app { min-height: 100dvh; padding: 16px 14px 12px; }
      .topbar { padding-bottom: 15px; }
      .brand-mark { width: 38px; height: 38px; border-radius: 13px; }
      .status { padding: 6px 8px; font-size: 11px; }
      .conversation { padding: 20px 0 14px; }
      .welcome { padding-bottom: 24px; }
      .suggestion { padding: 9px 12px; font-size: 13px; }
      .bubble { max-width: 84%; padding: 11px 13px; }
      .message { gap: 8px; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        scroll-behavior: auto !important;
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
      }
    }
  </style>
</head>
<body>
  <main class="app">
    <header class="topbar">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M12 7c-4.1 0-7.2 2.9-7.2 7.1 0 3.2 2.2 5.4 7.2 5.4s7.2-2.2 7.2-5.4C19.2 9.9 16.1 7 12 7Z" fill="currentColor"/>
            <path d="M12 7c.2-2.2 1.6-3.5 3.8-3.8M12 7C10.8 5.4 9.2 5 7.4 5.7c.7 1.6 2.1 2.1 4.6 1.3Zm0 0c1.8-1.6 3.7-1.6 5.5-.3-1.2 1.4-3 1.8-5.5.3Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div>
          <p class="brand-name">TOMATO</p>
          <p class="brand-caption">Food delivery support</p>
        </div>
      </div>
      <div class="status"><span class="status-dot"></span> Here to help</div>
    </header>

    <section class="conversation" id="conversation" aria-live="polite" aria-label="Chat messages">
      <div class="welcome" id="welcome">
        <div class="welcome-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M4.5 5.5h15v11h-8l-5 3v-3h-2v-11Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
            <path d="M8 9.5h8M8 12.5h5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
          </svg>
        </div>
        <h1>How can we help?</h1>
        <p>Ask us about your food delivery and we’ll do our best to point you in the right direction.</p>
        <div class="suggestions" aria-label="Suggested questions">
          <button class="suggestion" type="button" data-prompt="Where is my order?">Track my order</button>
          <button class="suggestion" type="button" data-prompt="My order is running late.">My order is late</button>
          <button class="suggestion" type="button" data-prompt="I need help with an issue with my delivery.">Help with a delivery</button>
        </div>
      </div>
    </section>

    <footer class="composer-wrap">
      <form class="composer" id="chat-form">
        <textarea id="message-input" rows="1" aria-label="Your message" placeholder="Type your message..." required></textarea>
        <button class="send" id="send-button" type="submit" aria-label="Send message" title="Send message">
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M4.5 12 20 4.5l-4.2 15-3.1-6.2L4.5 12Z" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="m12.7 13.3 4.1-4.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
          </svg>
        </button>
      </form>
      <p class="hint">Enter to send &middot; Shift + Enter for a new line</p>
    </footer>
  </main>

  <script>
    const form = document.getElementById("chat-form");
    const input = document.getElementById("message-input");
    const sendButton = document.getElementById("send-button");
    const conversation = document.getElementById("conversation");
    const welcome = document.getElementById("welcome");
    let waitingForReply = false;

    function scrollToLatest() {
      conversation.scrollTop = conversation.scrollHeight;
    }

    function addMessage(role, text, isError = false) {
      welcome.hidden = true;
      const row = document.createElement("div");
      row.className = `message ${role}${isError ? " error" : ""}`;

      const avatar = document.createElement("div");
      avatar.className = "avatar";
      avatar.textContent = role === "user" ? "YOU" : (isError ? "!" : "T");

      const bubble = document.createElement("div");
      bubble.className = "bubble";
      bubble.textContent = text;
      row.append(avatar, bubble);
      conversation.appendChild(row);
      scrollToLatest();
    }

    function showTyping() {
      const row = document.createElement("div");
      row.className = "message";
      row.id = "typing-indicator";
      const avatar = document.createElement("div");
      avatar.className = "avatar";
      avatar.textContent = "T";
      const dots = document.createElement("div");
      dots.className = "bubble typing";
      dots.setAttribute("aria-label", "TOMATO is typing");
      dots.innerHTML = "<span></span><span></span><span></span>";
      row.append(avatar, dots);
      conversation.appendChild(row);
      scrollToLatest();
    }

    function removeTyping() {
      document.getElementById("typing-indicator")?.remove();
    }

    async function sendMessage(text) {
      const message = text.trim();
      if (!message || waitingForReply) return;

      waitingForReply = true;
      sendButton.disabled = true;
      input.disabled = true;
      welcome.hidden = true;
      addMessage("user", message);
      showTyping();

      try {
        const response = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "text/plain" },
          body: message
        });
        const rawReply = await response.text();
        let reply;
        try {
          reply = JSON.parse(rawReply);
        } catch {
          reply = rawReply;
        }
        if (!response.ok) {
          const detail = typeof reply === "string" ? reply : (reply.detail || response.statusText);
          throw new Error(detail);
        }
        addMessage("assistant", typeof reply === "string" ? reply : JSON.stringify(reply));
      } catch (error) {
        const detail = error instanceof Error ? error.message : "Unknown error";
        addMessage("assistant", `Couldn't reach the chatbot API: ${detail}. Check that LocalAPI is running and try again.`, true);
      } finally {
        removeTyping();
        waitingForReply = false;
        sendButton.disabled = false;
        input.disabled = false;
        input.focus();
        scrollToLatest();
      }
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const message = input.value;
      input.value = "";
      input.style.height = "auto";
      sendMessage(message);
    });

    input.addEventListener("input", () => {
      input.style.height = "auto";
      input.style.height = `${Math.min(input.scrollHeight, 140)}px`;
    });

    input.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        form.requestSubmit();
      }
    });

    document.querySelectorAll("[data-prompt]").forEach((button) => {
      button.addEventListener("click", () => sendMessage(button.dataset.prompt));
    });
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def home() -> HTMLResponse:
    return HTMLResponse(CHAT_PAGE)


@app.post("/api/chat")
async def chat(text: str = Body(..., media_type="text/plain")) -> Response:
    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(120.0, connect=5.0)
        ) as client:
            response = await client.post(
                LOCAL_API_URL,
                content=text,
                headers={"Content-Type": "text/plain"},
            )
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Could not connect to LocalAPI at {LOCAL_API_URL}: {error}",
        ) from error

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers={
            "Content-Type": response.headers.get(
                "content-type", "application/json"
            )
        },
    )
