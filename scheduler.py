"""
BAESS.APP LinkedIn Scheduler
Entry point for GitHub Actions cron job.
Runs Mon/Wed/Fri — picks the right post type for each day:
  Monday    → Carousel
  Wednesday → Infographic
  Friday    → Static post

Usage:
  python scheduler.py                  # Auto-detect day
  python scheduler.py --type carousel  # Force a post type
  python scheduler.py --dry-run        # Generate content but don't post
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path

# ─── Load secrets from environment (GitHub Actions secrets) ──────────

def get_secrets() -> dict:
    return {
        "ANTHROPIC_API_KEY": os.environ.get("ANTHROPIC_API_KEY", ""),
        "LINKEDIN_ACCESS_TOKEN": os.environ.get("LINKEDIN_ACCESS_TOKEN", ""),
        "LINKEDIN_ORG_ID": os.environ.get("LINKEDIN_ORG_ID", ""),
        "LINKEDIN_MODE": os.environ.get("LINKEDIN_MODE", "mock"),
        "TELEGRAM_BOT_TOKEN": os.environ.get("TELEGRAM_BOT_TOKEN", ""),
        "TELEGRAM_CHAT_ID": os.environ.get("TELEGRAM_CHAT_ID", ""),
    }


def get_post_type_for_day() -> str:
    """Return the post type for today's weekday."""
    day = datetime.now(timezone.utc).weekday()  # 0=Mon, 2=Wed, 4=Fri
    schedule = {0: "carousel", 2: "infographic", 4: "static"}
    return schedule.get(day, "static")


def run_scheduler(post_type: str = None, dry_run: bool = False):
    from engine.content_gen import generate_content
    from engine.topic_library import get_next_topic
    from engine.linkedin_poster import post_content, load_history
    from engine.telegram_notify import send_post_notification, send_success_notification, send_error_notification

    secrets = get_secrets()

    if not secrets["ANTHROPIC_API_KEY"]:
        print("ERROR: ANTHROPIC_API_KEY not set in environment.")
        sys.exit(1)

    # Determine post type
    if not post_type:
        post_type = get_post_type_for_day()

    print(f"[{datetime.now(timezone.utc).isoformat()}] Running scheduler: post_type={post_type}, dry_run={dry_run}")

    # Get next topic
    history = load_history()
    topic = get_next_topic(history, post_type)
    if not topic:
        print(f"ERROR: No topic found for post_type={post_type}")
        sys.exit(1)

    print(f"Selected topic: [{topic['id']}] {topic['title']}")

    # Generate content
    print("Generating content with Claude Haiku...")
    content = generate_content(topic, secrets["ANTHROPIC_API_KEY"])
    if not content:
        print("ERROR: Content generation returned None.")
        sys.exit(1)

    print(f"Content generated: {len(str(content))} chars")

    # Log generated content
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"generated_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w") as f:
        json.dump(content, f, indent=2)
    print(f"Content saved to: {output_file}")

    if dry_run:
        print("DRY RUN complete. Content saved but not posted.")
        return

    # Send Telegram preview if configured
    if secrets["TELEGRAM_BOT_TOKEN"] and secrets["TELEGRAM_CHAT_ID"]:
        print("Sending Telegram preview...")
        send_post_notification(content, secrets["TELEGRAM_BOT_TOKEN"], secrets["TELEGRAM_CHAT_ID"])

    # Post to LinkedIn
    print(f"Posting (mode: {secrets['LINKEDIN_MODE']})...")
    result = post_content(content, secrets)

    if result["success"]:
        print(f"SUCCESS: {result['message']}")
        if secrets["TELEGRAM_BOT_TOKEN"] and secrets["TELEGRAM_CHAT_ID"]:
            send_success_notification(
                content.get("title", ""),
                post_type,
                secrets["TELEGRAM_BOT_TOKEN"],
                secrets["TELEGRAM_CHAT_ID"],
            )
    else:
        print(f"FAILED: {result['message']}")
        if secrets["TELEGRAM_BOT_TOKEN"] and secrets["TELEGRAM_CHAT_ID"]:
            send_error_notification(
                content.get("title", ""),
                result["message"],
                secrets["TELEGRAM_BOT_TOKEN"],
                secrets["TELEGRAM_CHAT_ID"],
            )
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="BAESS LinkedIn Scheduler")
    parser.add_argument("--type", choices=["carousel", "infographic", "static"], help="Force post type")
    parser.add_argument("--dry-run", action="store_true", help="Generate but don't post")
    args = parser.parse_args()
    run_scheduler(post_type=args.type, dry_run=args.dry_run)
