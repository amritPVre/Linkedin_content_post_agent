"""
Telegram Notification Bot for BAESS.APP LinkedIn Automation
Sends a preview of generated content to your Telegram chat.
You approve (✅) or skip (❌) before the post goes live.

Setup:
1. Message @BotFather on Telegram → /newbot → copy the token
2. Message your bot once to get your chat_id (use /getid or check updates)
3. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to Streamlit secrets
"""

import requests
from typing import Optional


def _send_message(bot_token: str, chat_id: str, text: str, parse_mode: str = "HTML") -> Optional[dict]:
    """Send a message via Telegram Bot API."""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    try:
        resp = requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Telegram send error: {e}")
        return None


def _truncate(text: str, max_len: int = 400) -> str:
    if len(text) > max_len:
        return text[:max_len] + "..."
    return text


def send_carousel_preview(content: dict, bot_token: str, chat_id: str) -> bool:
    """Send carousel content preview to Telegram."""
    slides = content.get("slides", [])
    slide_summary = ""
    for s in slides[:3]:
        slide_summary += f"  <b>Slide {s.get('slide_number','')}: {s.get('headline','')}</b>\n"

    caption = _truncate(content.get("caption", ""), 300)
    hashtags = content.get("hashtags", "")

    msg = f"""🎠 <b>CAROUSEL POST READY</b>

📌 <b>Topic:</b> {content.get('title', '')}

<b>Slides preview:</b>
{slide_summary}
<b>Caption preview:</b>
<i>{caption}</i>

<b>Hashtags:</b> {hashtags[:150]}

---
Reply ✅ to approve or ❌ to skip in the Streamlit dashboard."""

    result = _send_message(bot_token, chat_id, msg)
    return result is not None


def send_static_preview(content: dict, bot_token: str, chat_id: str) -> bool:
    """Send static post content preview to Telegram."""
    post_text = _truncate(content.get("post_text", ""), 400)
    hashtags = content.get("hashtags", "")

    msg = f"""📝 <b>STATIC POST READY</b>

📌 <b>Topic:</b> {content.get('title', '')}

<b>Post preview:</b>
<i>{post_text}</i>

<b>Hashtags:</b> {hashtags[:150]}

---
Reply ✅ to approve or ❌ to skip in the Streamlit dashboard."""

    result = _send_message(bot_token, chat_id, msg)
    return result is not None


def send_infographic_preview(content: dict, bot_token: str, chat_id: str) -> bool:
    """Send infographic content preview to Telegram."""
    infographic = content.get("infographic", {})
    caption = _truncate(content.get("caption", ""), 300)
    hashtags = content.get("hashtags", "")
    key_stat = infographic.get("key_stat", "")

    msg = f"""📊 <b>INFOGRAPHIC POST READY</b>

📌 <b>Topic:</b> {content.get('title', '')}
🔢 <b>Key stat:</b> {key_stat}

<b>Caption preview:</b>
<i>{caption}</i>

<b>Hashtags:</b> {hashtags[:150]}

---
Reply ✅ to approve or ❌ to skip in the Streamlit dashboard."""

    result = _send_message(bot_token, chat_id, msg)
    return result is not None


def send_post_notification(content: dict, bot_token: str, chat_id: str) -> bool:
    """Route to correct preview sender based on post type."""
    if not bot_token or not chat_id:
        return False

    post_type = content.get("post_type", "static")
    senders = {
        "carousel": send_carousel_preview,
        "static": send_static_preview,
        "infographic": send_infographic_preview,
    }
    sender = senders.get(post_type, send_static_preview)
    return sender(content, bot_token, chat_id)


def send_success_notification(title: str, post_type: str, bot_token: str, chat_id: str) -> bool:
    """Send a success notification after a post goes live."""
    if not bot_token or not chat_id:
        return False
    emoji = {"carousel": "🎠", "static": "📝", "infographic": "📊"}.get(post_type, "📄")
    msg = f"{emoji} <b>POST PUBLISHED</b>\n\n{title}\n\nCheck your BAESS.APP LinkedIn page!"
    result = _send_message(bot_token, chat_id, msg)
    return result is not None


def send_error_notification(title: str, error: str, bot_token: str, chat_id: str) -> bool:
    """Send an error notification if posting fails."""
    if not bot_token or not chat_id:
        return False
    msg = f"⚠️ <b>POST FAILED</b>\n\n<b>Topic:</b> {title}\n<b>Error:</b> {error[:300]}\n\nCheck the BAESS LinkedIn dashboard."
    result = _send_message(bot_token, chat_id, msg)
    return result is not None


def test_connection(bot_token: str, chat_id: str) -> bool:
    """Test Telegram bot connection. Returns True if successful."""
    msg = "✅ BAESS.APP LinkedIn Bot connected successfully! You will receive content previews here before they post."
    result = _send_message(bot_token, chat_id, msg)
    return result is not None
