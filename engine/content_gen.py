"""
BAESS.APP LinkedIn Content Generator
Uses Claude Haiku to generate carousel, static, and infographic post content.
"""

import json
import re
import anthropic
from typing import Optional


BRAND_VOICE = """
You are the content writer for BAESS.APP, an AI-powered solar PV and BESS engineering platform.
The founder has 13+ years of experience in solar across India, GCC, and APAC.

Brand voice:
- Expert but accessible — write like a senior solar engineer explaining to a peer, not a textbook
- Data-driven — use real numbers, formulas, and engineering specifics
- Direct — no fluff, no buzzwords like "revolutionize" or "game-changing"
- Subtly promotes BAESS.APP as a tool, never as a hard sell
- Audience: solar engineers, EPC contractors, project developers, O&M teams in India, GCC, APAC, US

LinkedIn content rules:
- Hook in the first line — make it stop-the-scroll
- No external links in the post body (put them in first comment)
- Use line breaks generously for readability
- End with a clear CTA (question, poll suggestion, or soft BAESS.APP mention)
- Hashtags go at the very end, on their own lines
"""


def _call_claude(prompt: str, api_key: str, max_tokens: int = 1500) -> str:
    """Call Claude Haiku and return text response."""
    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
        system=BRAND_VOICE,
    )
    return message.content[0].text.strip()


def generate_carousel_content(topic: dict, api_key: str) -> dict:
    """
    Generate a 5-slide carousel post.
    Returns dict with slides list and caption.
    """
    hashtags = " ".join(topic.get("hashtags", []))
    prompt = f"""
Create a 5-slide LinkedIn carousel post about: "{topic['title']}"

Angle: {topic['angle']}

Return ONLY valid JSON in this exact format, no other text:
{{
  "caption": "The full LinkedIn post caption (150-300 words). Hook on line 1. Use line breaks. End with a question CTA. NO hashtags here.",
  "hashtags": "{hashtags}",
  "slides": [
    {{
      "slide_number": 1,
      "type": "cover",
      "headline": "Bold attention-grabbing headline (max 8 words)",
      "subheadline": "Supporting context (max 12 words)",
      "emoji": "One relevant emoji"
    }},
    {{
      "slide_number": 2,
      "type": "problem",
      "headline": "The problem or insight (max 8 words)",
      "body": "2-3 bullet points of key data or facts. Each bullet on new line starting with •",
      "stat": "One striking statistic if applicable"
    }},
    {{
      "slide_number": 3,
      "type": "deep_dive",
      "headline": "Core engineering concept (max 8 words)",
      "body": "3-4 bullet points with technical detail. Each bullet on new line starting with •",
      "formula_or_rule": "Key formula, rule of thumb, or number to remember"
    }},
    {{
      "slide_number": 4,
      "type": "solution",
      "headline": "The solution or best practice (max 8 words)",
      "body": "3 actionable points. Each on new line starting with →",
      "baess_tie_in": "One sentence on how BAESS.APP helps with this (subtle, not salesy)"
    }},
    {{
      "slide_number": 5,
      "type": "cta",
      "headline": "Closing thought or question (max 10 words)",
      "body": "2-sentence summary of key takeaway",
      "cta": "Follow BAESS.APP for more solar engineering insights"
    }}
  ]
}}
"""
    raw = _call_claude(prompt, api_key, max_tokens=2000)
    # Strip any markdown code fences if present
    raw = re.sub(r"```json\s*|```\s*", "", raw).strip()
    try:
        data = json.loads(raw)
        data["topic_id"] = topic["id"]
        data["post_type"] = "carousel"
        data["title"] = topic["title"]
        return data
    except json.JSONDecodeError:
        # Fallback: return raw text wrapped in structure
        return {
            "topic_id": topic["id"],
            "post_type": "carousel",
            "title": topic["title"],
            "caption": raw,
            "hashtags": hashtags,
            "slides": [],
            "parse_error": True,
        }


def generate_static_post_content(topic: dict, api_key: str) -> dict:
    """
    Generate a static text + image post.
    Returns dict with post_text and image_prompt.
    """
    hashtags = " ".join(topic.get("hashtags", []))
    prompt = f"""
Create a LinkedIn static post about: "{topic['title']}"

Angle: {topic['angle']}

Return ONLY valid JSON in this exact format, no other text:
{{
  "post_text": "The full LinkedIn post (250-400 words). First line is the hook — make it stop-the-scroll. Use short paragraphs (2-3 lines max). Include 1-2 specific technical data points or numbers. End with an engaging question to drive comments. NO hashtags in this field.",
  "hashtags": "{hashtags}",
  "image_prompt": "A detailed prompt for generating an infographic-style image using AI image generation. Describe layout, colors, key text elements, and visual style. Should be clean, professional, and suited for LinkedIn. Include BAESS.APP branding subtly. 80-120 words.",
  "first_comment": "A short first comment (50-80 words) to post immediately after. Include the BAESS.APP website link here and 1-2 additional hashtags.",
  "topic_id": "{topic['id']}"
}}
"""
    raw = _call_claude(prompt, api_key, max_tokens=1500)
    raw = re.sub(r"```json\s*|```\s*", "", raw).strip()
    try:
        data = json.loads(raw)
        data["post_type"] = "static"
        data["title"] = topic["title"]
        return data
    except json.JSONDecodeError:
        return {
            "topic_id": topic["id"],
            "post_type": "static",
            "title": topic["title"],
            "post_text": raw,
            "hashtags": hashtags,
            "image_prompt": "",
            "first_comment": "",
            "parse_error": True,
        }


def generate_infographic_content(topic: dict, api_key: str) -> dict:
    """
    Generate an infographic post — structured data for visual rendering.
    Returns dict with infographic data and caption.
    """
    hashtags = " ".join(topic.get("hashtags", []))
    prompt = f"""
Create a LinkedIn infographic post about: "{topic['title']}"

Angle: {topic['angle']}

Return ONLY valid JSON in this exact format, no other text:
{{
  "caption": "LinkedIn caption for this infographic (150-250 words). Hook first. Explain what the infographic shows. End with a question CTA. NO hashtags.",
  "hashtags": "{hashtags}",
  "infographic": {{
    "title": "Bold infographic title (max 8 words)",
    "subtitle": "One line context (max 12 words)",
    "type": "comparison|stats|process|timeline",
    "sections": [
      {{
        "heading": "Section heading",
        "data_points": ["Key fact or number", "Key fact or number", "Key fact or number"]
      }},
      {{
        "heading": "Section heading",
        "data_points": ["Key fact or number", "Key fact or number", "Key fact or number"]
      }},
      {{
        "heading": "Section heading",
        "data_points": ["Key fact or number", "Key fact or number", "Key fact or number"]
      }}
    ],
    "key_stat": "The single most important number or fact to highlight big",
    "source_note": "Data source note (e.g. MNRE 2024, IEA 2025, or 'BAESS.APP analysis')",
    "footer": "baess.app | Solar PV & BESS Engineering Platform"
  }},
  "first_comment": "First comment text with BAESS.APP link and extra hashtags (50-80 words)"
}}
"""
    raw = _call_claude(prompt, api_key, max_tokens=1500)
    raw = re.sub(r"```json\s*|```\s*", "", raw).strip()
    try:
        data = json.loads(raw)
        data["post_type"] = "infographic"
        data["title"] = topic["title"]
        data["topic_id"] = topic["id"]
        return data
    except json.JSONDecodeError:
        return {
            "topic_id": topic["id"],
            "post_type": "infographic",
            "title": topic["title"],
            "caption": raw,
            "hashtags": hashtags,
            "infographic": {},
            "parse_error": True,
        }


def generate_content(topic: dict, api_key: str) -> Optional[dict]:
    """
    Main entry point. Routes to correct generator based on topic post_type.
    """
    post_type = topic.get("post_type", "static")
    generators = {
        "carousel": generate_carousel_content,
        "static": generate_static_post_content,
        "infographic": generate_infographic_content,
    }
    generator = generators.get(post_type, generate_static_post_content)
    return generator(topic, api_key)


def regenerate_with_custom_angle(
    topic: dict, custom_angle: str, api_key: str
) -> Optional[dict]:
    """
    Regenerate content with a custom angle override.
    Useful for manual adjustments in the Streamlit UI.
    """
    modified_topic = dict(topic)
    modified_topic["angle"] = custom_angle
    return generate_content(modified_topic, api_key)
