"""
LinkedIn Poster for BAESS.APP
Currently in MOCK MODE — saves posts to local JSON log.
To enable real posting: set LINKEDIN_MODE = "live" in secrets
and fill in LINKEDIN_ORG_ID + LINKEDIN_ACCESS_TOKEN.

LinkedIn API endpoints used:
  - POST https://api.linkedin.com/v2/ugcPosts  (text + image posts)
  - POST https://api.linkedin.com/v2/assets?action=registerUpload  (image upload)
"""

import json
import os
import requests
from datetime import datetime, timezone
from typing import Optional
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
HISTORY_FILE = DATA_DIR / "post_history.json"


# ─── History helpers ────────────────────────────────────────────────

def load_history() -> list:
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE) as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_to_history(record: dict):
    history = load_history()
    history.insert(0, record)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history[:200], f, indent=2)  # Keep last 200 records


def _make_record(content: dict, status: str, mode: str, error: str = "") -> dict:
    return {
        "id": f"post_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "topic_id": content.get("topic_id", ""),
        "title": content.get("title", ""),
        "post_type": content.get("post_type", ""),
        "status": status,          # "mock_saved" | "posted" | "failed" | "approved" | "skipped"
        "mode": mode,              # "mock" | "live"
        "linkedin_post_id": "",
        "error": error,
        "content_preview": _get_preview(content),
    }


def _get_preview(content: dict) -> str:
    """Extract a short preview string from content."""
    if "post_text" in content:
        return content["post_text"][:200]
    if "caption" in content:
        return content["caption"][:200]
    return content.get("title", "")[:200]


# ─── Mock posting ────────────────────────────────────────────────────

def post_mock(content: dict) -> dict:
    """
    Save post to local JSON history without actually posting.
    Returns a result dict.
    """
    record = _make_record(content, "mock_saved", "mock")
    save_to_history(record)
    return {
        "success": True,
        "mode": "mock",
        "message": f"Mock saved: {content.get('title', 'post')}",
        "record_id": record["id"],
    }


# ─── LinkedIn API helpers ─────────────────────────────────────────────

def _register_image_upload(access_token: str, org_id: str) -> Optional[dict]:
    """Register an image asset for upload with LinkedIn."""
    url = "https://api.linkedin.com/v2/assets?action=registerUpload"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }
    body = {
        "registerUploadRequest": {
            "recipes": ["urn:li:digitalmediaRecipe:feedshare-image"],
            "owner": f"urn:li:organization:{org_id}",
            "serviceRelationships": [
                {
                    "relationshipType": "OWNER",
                    "identifier": "urn:li:userGeneratedContent",
                }
            ],
        }
    }
    resp = requests.post(url, headers=headers, json=body, timeout=30)
    resp.raise_for_status()
    return resp.json()


def _upload_image_bytes(upload_url: str, image_bytes: bytes, access_token: str):
    """Upload image bytes to LinkedIn's upload URL."""
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "image/png",
    }
    resp = requests.put(upload_url, headers=headers, data=image_bytes, timeout=60)
    resp.raise_for_status()


def _upload_pdf_bytes(access_token: str, org_id: str, pdf_bytes: bytes, title: str) -> Optional[str]:
    """
    Upload a PDF document (carousel) to LinkedIn.
    Returns the document URN on success.
    """
    # Step 1: Initialize upload
    init_url = "https://api.linkedin.com/rest/documents"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "LinkedIn-Version": "202304",
    }
    init_body = {
        "initializeUploadRequest": {
            "owner": f"urn:li:organization:{org_id}",
        }
    }
    resp = requests.post(init_url, headers=headers, json=init_body, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    upload_url = data["value"]["uploadUrl"]
    document_urn = data["value"]["document"]

    # Step 2: Upload PDF
    upload_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/octet-stream",
    }
    resp = requests.put(upload_url, headers=upload_headers, data=pdf_bytes, timeout=120)
    resp.raise_for_status()
    return document_urn


def _build_ugc_post_body(org_id: str, text: str, media_urn: str = None, media_type: str = "IMAGE", document_title: str = "") -> dict:
    """Build the UGC post body for LinkedIn API."""
    author = f"urn:li:organization:{org_id}"

    if media_urn and media_type == "IMAGE":
        return {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "IMAGE",
                    "media": [
                        {
                            "status": "READY",
                            "description": {"text": ""},
                            "media": media_urn,
                            "title": {"text": ""},
                        }
                    ],
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }

    elif media_urn and media_type == "DOCUMENT":
        return {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "DOCUMENT",
                    "media": [
                        {
                            "status": "READY",
                            "media": media_urn,
                            "title": {"text": document_title or "Solar Engineering Guide"},
                        }
                    ],
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }
    else:
        return {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }


# ─── Live posting ─────────────────────────────────────────────────────

def post_live(content: dict, access_token: str, org_id: str, image_bytes: bytes = None, pdf_bytes: bytes = None) -> dict:
    """
    Post content to LinkedIn company page via official API.
    Handles text-only, text+image, and carousel (PDF) posts.
    """
    post_type = content.get("post_type", "static")
    text = content.get("post_text") or content.get("caption", "")
    hashtags = content.get("hashtags", "")
    full_text = f"{text}\n\n{hashtags}".strip()

    ugc_url = "https://api.linkedin.com/v2/ugcPosts"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }

    try:
        media_urn = None
        media_type = None

        # Upload image if provided
        if image_bytes and post_type in ("static", "infographic"):
            reg_data = _register_image_upload(access_token, org_id)
            upload_url = reg_data["value"]["uploadMechanism"]["com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"]["uploadUrl"]
            media_urn = reg_data["value"]["asset"]
            _upload_image_bytes(upload_url, image_bytes, access_token)
            media_type = "IMAGE"

        # Upload PDF carousel if provided
        if pdf_bytes and post_type == "carousel":
            media_urn = _upload_pdf_bytes(access_token, org_id, pdf_bytes, content.get("title", ""))
            media_type = "DOCUMENT"

        post_body = _build_ugc_post_body(org_id, full_text, media_urn, media_type, content.get("title", ""))
        resp = requests.post(ugc_url, headers=headers, json=post_body, timeout=30)
        resp.raise_for_status()

        linkedin_id = resp.headers.get("x-restli-id", "")
        record = _make_record(content, "posted", "live")
        record["linkedin_post_id"] = linkedin_id
        save_to_history(record)

        return {
            "success": True,
            "mode": "live",
            "message": f"Posted to LinkedIn: {linkedin_id}",
            "linkedin_post_id": linkedin_id,
            "record_id": record["id"],
        }

    except requests.HTTPError as e:
        error_msg = f"LinkedIn API error: {e.response.status_code} — {e.response.text[:300]}"
        record = _make_record(content, "failed", "live", error_msg)
        save_to_history(record)
        return {"success": False, "mode": "live", "message": error_msg}

    except Exception as e:
        error_msg = str(e)
        record = _make_record(content, "failed", "live", error_msg)
        save_to_history(record)
        return {"success": False, "mode": "live", "message": error_msg}


# ─── Main dispatcher ─────────────────────────────────────────────────

def post_content(content: dict, secrets: dict = None) -> dict:
    """
    Main posting entry point.
    Reads LINKEDIN_MODE from secrets to decide mock vs live.
    """
    if not secrets:
        secrets = {}

    mode = secrets.get("LINKEDIN_MODE", "mock").lower()

    if mode == "live":
        access_token = secrets.get("LINKEDIN_ACCESS_TOKEN", "")
        org_id = secrets.get("LINKEDIN_ORG_ID", "")
        if not access_token or not org_id:
            return {
                "success": False,
                "mode": "live",
                "message": "Missing LINKEDIN_ACCESS_TOKEN or LINKEDIN_ORG_ID in secrets.",
            }
        return post_live(content, access_token, org_id)
    else:
        return post_mock(content)
