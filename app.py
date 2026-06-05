"""
BAESS.APP LinkedIn Automation Dashboard
Streamlit app for content generation, review, and posting.
"""

import json
import streamlit as st
from datetime import datetime, timezone
from pathlib import Path

# ─── Page config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="BAESS LinkedIn Bot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Secrets helper ──────────────────────────────────────────────────
def get_secret(key: str, default: str = "") -> str:
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

ANTHROPIC_KEY = get_secret("ANTHROPIC_API_KEY")
LINKEDIN_MODE = get_secret("LINKEDIN_MODE", "mock")
LINKEDIN_TOKEN = get_secret("LINKEDIN_ACCESS_TOKEN")
LINKEDIN_ORG = get_secret("LINKEDIN_ORG_ID")
TELEGRAM_TOKEN = get_secret("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT = get_secret("TELEGRAM_CHAT_ID")

# ─── Imports ─────────────────────────────────────────────────────────
try:
    from engine.content_gen import generate_content, regenerate_with_custom_angle
    from engine.topic_library import (
        get_all_topics, get_topics_by_type, get_topics_by_pillar,
        TOPIC_PILLARS, get_next_topic, get_pillar_labels
    )
    from engine.linkedin_poster import post_content, load_history, save_to_history
    from engine.telegram_notify import send_post_notification, test_connection
    from engine.carousel_renderer import get_slide_preview_data, render_carousel_to_pdf
    from engine.infographic_renderer import render_infographic_to_html
    ENGINE_OK = True
except ImportError as e:
    ENGINE_OK = False
    ENGINE_ERROR = str(e)

# ─── Data persistence ────────────────────────────────────────────────
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
QUEUE_FILE = DATA_DIR / "content_queue.json"

def load_queue() -> list:
    if QUEUE_FILE.exists():
        try:
            return json.loads(QUEUE_FILE.read_text())
        except Exception:
            return []
    return []

def save_queue(queue: list):
    QUEUE_FILE.write_text(json.dumps(queue, indent=2))

def add_to_queue(content: dict):
    queue = load_queue()
    content["queued_at"] = datetime.now(timezone.utc).isoformat()
    content["queue_status"] = "pending"
    queue.insert(0, content)
    save_queue(queue[:50])

def update_queue_status(queued_at: str, status: str):
    queue = load_queue()
    for item in queue:
        if item.get("queued_at") == queued_at:
            item["queue_status"] = status
    save_queue(queue)

# ─── Sidebar ─────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://via.placeholder.com/200x60/F59E0B/0F172A?text=BAESS.APP", use_column_width=True)
    st.markdown("### LinkedIn Automation")
    st.markdown("---")

    # Status indicators
    api_ok = bool(ANTHROPIC_KEY)
    li_ok = bool(LINKEDIN_TOKEN and LINKEDIN_ORG)
    tg_ok = bool(TELEGRAM_TOKEN and TELEGRAM_CHAT)

    st.markdown("**System status**")
    st.markdown(f"{'🟢' if api_ok else '🔴'} Claude Haiku API")
    st.markdown(f"{'🟢' if li_ok else '🟡'} LinkedIn API ({'live' if LINKEDIN_MODE == 'live' else 'mock mode'})")
    st.markdown(f"{'🟢' if tg_ok else '🟡'} Telegram alerts")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["Generate Content", "Content Queue", "Post History", "Settings & Setup"],
        label_visibility="collapsed",
    )

# ─── Error guard ─────────────────────────────────────────────────────
if not ENGINE_OK:
    st.error(f"Engine import error: {ENGINE_ERROR}")
    st.info("Make sure all dependencies are installed. Check requirements.txt.")
    st.stop()

if not ANTHROPIC_KEY:
    st.warning("⚠️ ANTHROPIC_API_KEY not found in secrets. Add it to continue.")
    st.code("""
# In Streamlit Cloud: Settings → Secrets → paste:
ANTHROPIC_API_KEY = "sk-ant-..."
LINKEDIN_MODE = "mock"
    """)
    st.stop()

# ═══════════════════════════════════════════════════════════════════════
# PAGE 1: GENERATE CONTENT
# ═══════════════════════════════════════════════════════════════════════
if page == "Generate Content":
    st.title("⚡ Generate LinkedIn Content")
    st.markdown("Generate AI-powered posts for the BAESS.APP LinkedIn company page.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Post settings")

        post_type = st.selectbox(
            "Post type",
            ["carousel", "infographic", "static"],
            format_func=lambda x: {
                "carousel": "🎠 Carousel (PDF, 5 slides)",
                "infographic": "📊 Infographic (visual data)",
                "static": "📝 Static post (text + image)",
            }[x],
        )

        # Topic selection
        pillar_labels = get_pillar_labels()
        pillar_choice = st.selectbox(
            "Content pillar",
            list(pillar_labels.keys()),
            format_func=lambda k: pillar_labels[k],
        )

        pillar_topics = get_topics_by_pillar(pillar_choice)
        type_filtered = [t for t in pillar_topics if t["post_type"] == post_type]
        all_pillar = pillar_topics  # fallback if no type match

        topic_pool = type_filtered if type_filtered else all_pillar
        topic_options = {t["id"]: f"[{t['post_type'].upper()}] {t['title']}" for t in topic_pool}

        selected_id = st.selectbox(
            "Topic",
            list(topic_options.keys()),
            format_func=lambda k: topic_options[k],
        )
        selected_topic = next((t for t in get_all_topics() if t["id"] == selected_id), None)

        if selected_topic:
            st.caption(f"**Angle:** {selected_topic['angle']}")

        custom_angle = st.text_area(
            "Custom angle (optional)",
            placeholder="Override the default angle with your own direction...",
            height=80,
        )

        st.markdown("---")
        generate_btn = st.button("🚀 Generate content", type="primary", use_container_width=True)

    with col2:
        st.subheader("Auto-suggest")
        history = load_history()
        auto_topic = get_next_topic(history, post_type)
        if auto_topic:
            st.info(f"**Next up (auto):** {auto_topic['title']}")
            st.caption(f"Pillar: {pillar_labels.get(auto_topic['pillar'], auto_topic['pillar'])}")
            if st.button("Use auto-suggested topic", use_container_width=True):
                selected_topic = auto_topic
                selected_id = auto_topic["id"]

        st.markdown("---")
        st.markdown("**This week's schedule**")
        days = [
            ("Monday", "🎠 Carousel"),
            ("Wednesday", "📊 Infographic"),
            ("Friday", "📝 Static post"),
        ]
        for day, ptype in days:
            st.markdown(f"- **{day}** → {ptype}")

    # ─── Generate ──────────────────────────────────────────────────
    if generate_btn and selected_topic:
        with st.spinner("Generating with Claude Haiku..."):
            try:
                if custom_angle.strip():
                    content = regenerate_with_custom_angle(selected_topic, custom_angle.strip(), ANTHROPIC_KEY)
                else:
                    content = generate_content(selected_topic, ANTHROPIC_KEY)

                if content:
                    st.session_state["last_generated"] = content
                    st.success(f"Content generated for: **{content.get('title', '')}**")
                else:
                    st.error("Generation returned empty content. Try again.")
            except Exception as e:
                st.error(f"Generation error: {e}")

    # ─── Preview generated content ─────────────────────────────────
    if "last_generated" in st.session_state:
        content = st.session_state["last_generated"]
        ptype = content.get("post_type", "static")

        st.markdown("---")
        st.subheader(f"Preview — {content.get('title', '')}")

        tab1, tab2, tab3 = st.tabs(["Content", "Raw JSON", "Actions"])

        with tab1:
            if ptype == "carousel":
                slides = get_slide_preview_data(content)
                if slides:
                    for slide in slides:
                        with st.container():
                            bg = slide["bg_color"]
                            acc = slide["accent_color"]
                            txt = slide["text_color"]
                            st.markdown(
                                f"""<div style="background:{bg};border-radius:12px;padding:20px 24px;margin-bottom:12px;border-left:4px solid {acc}">
                                <span style="color:{acc};font-size:11px;font-weight:700;letter-spacing:2px">SLIDE {slide['number']} · {slide['type'].upper()}</span>
                                <div style="color:{txt};font-size:20px;font-weight:700;margin-top:8px">{slide['headline']}</div>
                                <div style="color:#94A3B8;font-size:14px;margin-top:6px;white-space:pre-line">{slide['body']}</div>
                                {f'<div style="color:{acc};font-size:13px;margin-top:10px;font-style:italic">{slide["extra"]}</div>' if slide['extra'] else ''}
                                </div>""",
                                unsafe_allow_html=True,
                            )
                st.markdown("**Caption:**")
                st.text_area("caption_preview", content.get("caption", ""), height=150, label_visibility="collapsed", key="cap_prev")
                st.markdown(f"**Hashtags:** `{content.get('hashtags', '')}`")

            elif ptype == "infographic":
                infographic = content.get("infographic", {})
                if infographic:
                    st.markdown(f"### {infographic.get('title', '')}")
                    st.markdown(f"*{infographic.get('subtitle', '')}*")
                    if infographic.get("key_stat"):
                        st.metric("Key stat", infographic["key_stat"])
                    for section in infographic.get("sections", []):
                        st.markdown(f"**{section.get('heading', '')}**")
                        for dp in section.get("data_points", []):
                            st.markdown(f"- {dp}")
                st.markdown("**Caption:**")
                st.text_area("inf_cap_prev", content.get("caption", ""), height=150, label_visibility="collapsed", key="inf_cap")
                st.markdown(f"**Hashtags:** `{content.get('hashtags', '')}`")

            elif ptype == "static":
                st.text_area("post_text_prev", content.get("post_text", ""), height=250, label_visibility="collapsed", key="st_prev")
                st.markdown(f"**Hashtags:** `{content.get('hashtags', '')}`")
                if content.get("image_prompt"):
                    with st.expander("Image prompt (for AI image generation)"):
                        st.text(content["image_prompt"])
                if content.get("first_comment"):
                    with st.expander("First comment"):
                        st.text(content["first_comment"])

        with tab2:
            st.json(content)

        with tab3:
            colA, colB, colC = st.columns(3)
            with colA:
                if st.button("📥 Add to queue", use_container_width=True):
                    add_to_queue(content)
                    st.success("Added to content queue!")

            with colB:
                if st.button("📬 Send Telegram preview", use_container_width=True, disabled=not tg_ok):
                    if tg_ok:
                        ok = send_post_notification(content, TELEGRAM_TOKEN, TELEGRAM_CHAT)
                        st.success("Telegram preview sent!") if ok else st.error("Telegram send failed.")
                    else:
                        st.warning("Telegram not configured.")

            with colC:
                if st.button("🚀 Post now", use_container_width=True, type="primary"):
                    with st.spinner("Posting..."):
                        result = post_content(content, {
                            "LINKEDIN_MODE": LINKEDIN_MODE,
                            "LINKEDIN_ACCESS_TOKEN": LINKEDIN_TOKEN,
                            "LINKEDIN_ORG_ID": LINKEDIN_ORG,
                        })
                    if result["success"]:
                        st.success(f"✅ {result['message']}")
                        update_queue_status(content.get("queued_at", ""), "posted")
                    else:
                        st.error(f"❌ {result['message']}")

            if ptype == "carousel":
                st.markdown("---")
                if st.button("⬇️ Download carousel PDF", use_container_width=True):
                    pdf_bytes = render_carousel_to_pdf(content)
                    if pdf_bytes:
                        st.download_button(
                            "Save PDF",
                            data=pdf_bytes,
                            file_name=f"carousel_{content.get('topic_id', 'post')}.pdf",
                            mime="application/pdf",
                        )
                    else:
                        st.warning("PDF export requires WeasyPrint. Not available in Streamlit Cloud. Use the carousel slides above for manual upload.")


# ═══════════════════════════════════════════════════════════════════════
# PAGE 2: CONTENT QUEUE
# ═══════════════════════════════════════════════════════════════════════
elif page == "Content Queue":
    st.title("📋 Content Queue")
    queue = load_queue()

    if not queue:
        st.info("No content in queue. Generate content and add it here.")
    else:
        pending = [q for q in queue if q.get("queue_status") == "pending"]
        posted = [q for q in queue if q.get("queue_status") != "pending"]

        st.markdown(f"**{len(pending)} pending** · {len(posted)} posted/processed")

        for item in pending:
            with st.container():
                col1, col2, col3, col4 = st.columns([4, 1, 1, 1])
                with col1:
                    ptype_emoji = {"carousel": "🎠", "infographic": "📊", "static": "📝"}.get(item.get("post_type"), "📄")
                    st.markdown(f"{ptype_emoji} **{item.get('title', 'Untitled')}**")
                    queued_at = item.get("queued_at", "")[:16].replace("T", " ")
                    st.caption(f"Queued: {queued_at} UTC")
                with col2:
                    st.caption(item.get("post_type", "").upper())
                with col3:
                    if st.button("Post", key=f"post_{item.get('queued_at')}", type="primary"):
                        with st.spinner("Posting..."):
                            result = post_content(item, {
                                "LINKEDIN_MODE": LINKEDIN_MODE,
                                "LINKEDIN_ACCESS_TOKEN": LINKEDIN_TOKEN,
                                "LINKEDIN_ORG_ID": LINKEDIN_ORG,
                            })
                        if result["success"]:
                            update_queue_status(item["queued_at"], "posted")
                            st.success("Posted!")
                            st.rerun()
                        else:
                            st.error(result["message"])
                with col4:
                    if st.button("Skip", key=f"skip_{item.get('queued_at')}"):
                        update_queue_status(item["queued_at"], "skipped")
                        st.rerun()
                st.divider()


# ═══════════════════════════════════════════════════════════════════════
# PAGE 3: POST HISTORY
# ═══════════════════════════════════════════════════════════════════════
elif page == "Post History":
    st.title("📜 Post History")
    history = load_history()

    if not history:
        st.info("No posts yet. History will appear here after generating and posting content.")
    else:
        # Summary metrics
        total = len(history)
        posted = len([h for h in history if h.get("status") == "posted"])
        mocked = len([h for h in history if h.get("status") == "mock_saved"])
        failed = len([h for h in history if h.get("status") == "failed"])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total", total)
        m2.metric("Posted (live)", posted)
        m3.metric("Mock saved", mocked)
        m4.metric("Failed", failed)

        st.markdown("---")

        # Filter
        filter_type = st.selectbox("Filter by type", ["All", "carousel", "infographic", "static"])
        filtered = history if filter_type == "All" else [h for h in history if h.get("post_type") == filter_type]

        for record in filtered[:30]:
            status_emoji = {
                "posted": "✅",
                "mock_saved": "💾",
                "failed": "❌",
                "skipped": "⏭️",
            }.get(record.get("status"), "❓")

            with st.expander(f"{status_emoji} [{record.get('post_type','').upper()}] {record.get('title', 'Untitled')} — {record.get('timestamp','')[:10]}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Status:** {record.get('status')}")
                    st.markdown(f"**Mode:** {record.get('mode')}")
                    st.markdown(f"**Topic ID:** `{record.get('topic_id')}`")
                with col2:
                    st.markdown(f"**Timestamp:** {record.get('timestamp', '')[:19]} UTC")
                    if record.get("linkedin_post_id"):
                        st.markdown(f"**LinkedIn ID:** `{record.get('linkedin_post_id')}`")
                    if record.get("error"):
                        st.error(f"Error: {record.get('error')}")
                if record.get("content_preview"):
                    st.text_area("Preview", record["content_preview"], height=100, label_visibility="collapsed", key=f"prev_{record.get('id')}")


# ═══════════════════════════════════════════════════════════════════════
# PAGE 4: SETTINGS & SETUP
# ═══════════════════════════════════════════════════════════════════════
elif page == "Settings & Setup":
    st.title("⚙️ Settings & Setup")

    # ── Secrets status ──────────────────────────────────────────────
    st.subheader("1. Secrets configuration")
    st.markdown("Add these to **Streamlit Cloud → Settings → Secrets** (TOML format):")

    st.code("""# Required
ANTHROPIC_API_KEY = "sk-ant-api03-..."

# LinkedIn (add when API is approved)
LINKEDIN_MODE = "mock"           # Change to "live" when ready
LINKEDIN_ACCESS_TOKEN = ""       # From LinkedIn Developer Portal
LINKEDIN_ORG_ID = ""             # Your company page numeric ID

# Optional: Telegram alerts
TELEGRAM_BOT_TOKEN = ""          # From @BotFather
TELEGRAM_CHAT_ID = ""            # Your personal chat ID
""", language="toml")

    st.markdown("**Current secret status:**")
    secrets_status = {
        "ANTHROPIC_API_KEY": bool(ANTHROPIC_KEY),
        "LINKEDIN_MODE": LINKEDIN_MODE,
        "LINKEDIN_ACCESS_TOKEN": bool(LINKEDIN_TOKEN),
        "LINKEDIN_ORG_ID": bool(LINKEDIN_ORG),
        "TELEGRAM_BOT_TOKEN": bool(TELEGRAM_TOKEN),
        "TELEGRAM_CHAT_ID": bool(TELEGRAM_CHAT),
    }
    for key, val in secrets_status.items():
        if isinstance(val, bool):
            st.markdown(f"{'✅' if val else '❌'} `{key}`")
        else:
            st.markdown(f"ℹ️ `{key}` = `{val}`")

    # ── LinkedIn API guide ──────────────────────────────────────────
    st.markdown("---")
    st.subheader("2. LinkedIn API setup guide")

    with st.expander("Step-by-step LinkedIn API setup"):
        st.markdown("""
**Step 1: Create LinkedIn Developer App**
1. Go to [developer.linkedin.com](https://developer.linkedin.com)
2. Click "Create App"
3. Fill in: App Name = "BAESS LinkedIn Bot", Company = BAESS.APP page, Logo, Privacy Policy URL
4. Submit

**Step 2: Request company page permissions**
1. In your app → Products tab
2. Request access to: "Share on LinkedIn" (gives `w_organization_social`)
3. Also request: "Sign In with LinkedIn using OpenID Connect" (for auth)

**Step 3: Generate access token**
1. Go to OAuth 2.0 Tools in your Developer App
2. Select scopes: `w_organization_social`, `r_organization_social`, `rw_organization_admin`
3. Generate token (valid 60 days — refresh before expiry)

**Step 4: Find your Company Page Organization ID**
1. Go to your BAESS.APP LinkedIn company page
2. Click "Admin tools" → look at the URL
3. Format: `https://www.linkedin.com/company/XXXXXXX/admin/`
4. That number is your `LINKEDIN_ORG_ID`

**Step 5: Flip the switch**
1. Add `LINKEDIN_ACCESS_TOKEN` and `LINKEDIN_ORG_ID` to Streamlit secrets
2. Change `LINKEDIN_MODE` from `"mock"` to `"live"`
3. Test with one manual post first
""")

    # ── GitHub Actions secrets ──────────────────────────────────────
    st.markdown("---")
    st.subheader("3. GitHub Actions secrets")
    st.markdown("Add these same secrets to your GitHub repo: **Settings → Secrets → Actions**")
    st.code("""ANTHROPIC_API_KEY
LINKEDIN_ACCESS_TOKEN
LINKEDIN_ORG_ID
LINKEDIN_MODE
TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID""")
    st.markdown("The GitHub Actions cron will run **Mon/Wed/Fri at 8:30 AM IST** automatically.")

    # ── Telegram test ───────────────────────────────────────────────
    st.markdown("---")
    st.subheader("4. Test Telegram connection")
    if tg_ok:
        if st.button("Send test Telegram message"):
            ok = test_connection(TELEGRAM_TOKEN, TELEGRAM_CHAT)
            st.success("Telegram working! ✅") if ok else st.error("Telegram failed. Check token and chat ID.")
    else:
        st.info("Configure TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in secrets to enable.")
        with st.expander("How to set up Telegram bot"):
            st.markdown("""
1. Open Telegram → search **@BotFather**
2. Send `/newbot` → choose a name → copy the token
3. Send any message to your new bot
4. Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
5. Find your `chat.id` in the response
6. Add both to Streamlit secrets
""")

    # ── Topic library stats ─────────────────────────────────────────
    st.markdown("---")
    st.subheader("5. Topic library")
    all_topics = get_all_topics()
    pillar_labels = get_pillar_labels()

    cols = st.columns(len(TOPIC_PILLARS))
    for i, (pkey, pdata) in enumerate(TOPIC_PILLARS.items()):
        with cols[i]:
            count = len(pdata["topics"])
            st.metric(pdata["label"], f"{count} topics")

    st.markdown(f"**Total topics in library:** {len(all_topics)}")
    by_type = {}
    for t in all_topics:
        by_type[t["post_type"]] = by_type.get(t["post_type"], 0) + 1
    for ptype, count in by_type.items():
        st.markdown(f"- {ptype}: {count} topics")
