"""
Carousel Renderer for BAESS.APP LinkedIn Posts
Converts Claude-generated slide JSON into styled HTML → PDF
for upload as a LinkedIn document (carousel) post.
"""

import io
import base64
from typing import Optional

# Color palette for carousel slides
SLIDE_COLORS = {
    "cover": {"bg": "#0F172A", "accent": "#F59E0B", "text": "#FFFFFF", "sub": "#94A3B8"},
    "problem": {"bg": "#1E1B4B", "accent": "#818CF8", "text": "#FFFFFF", "sub": "#C7D2FE"},
    "deep_dive": {"bg": "#0C4A6E", "accent": "#38BDF8", "text": "#FFFFFF", "sub": "#BAE6FD"},
    "solution": {"bg": "#064E3B", "accent": "#34D399", "text": "#FFFFFF", "sub": "#A7F3D0"},
    "cta": {"bg": "#F59E0B", "accent": "#0F172A", "text": "#0F172A", "sub": "#1E3A5F"},
}

SLIDE_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Arial', 'Helvetica Neue', sans-serif; }
.slide {
    width: 1080px;
    height: 1080px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: flex-start;
    padding: 80px;
    position: relative;
    page-break-after: always;
    overflow: hidden;
}
.slide-number {
    position: absolute;
    top: 32px;
    right: 40px;
    font-size: 14px;
    font-weight: 600;
    opacity: 0.5;
}
.brand-tag {
    position: absolute;
    bottom: 36px;
    left: 80px;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 2px;
    opacity: 0.7;
}
.accent-bar {
    width: 60px;
    height: 5px;
    border-radius: 3px;
    margin-bottom: 28px;
}
.emoji { font-size: 52px; margin-bottom: 24px; display: block; }
.headline {
    font-size: 52px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 20px;
    max-width: 900px;
}
.subheadline {
    font-size: 24px;
    font-weight: 400;
    line-height: 1.4;
    opacity: 0.8;
    max-width: 820px;
}
.stat-box {
    display: inline-block;
    border-radius: 12px;
    padding: 16px 28px;
    margin-top: 28px;
    font-size: 22px;
    font-weight: 700;
}
.body-text {
    font-size: 26px;
    line-height: 1.7;
    max-width: 900px;
    white-space: pre-line;
}
.formula-box {
    border-left: 4px solid;
    padding: 16px 24px;
    margin-top: 28px;
    border-radius: 0 8px 8px 0;
    font-size: 20px;
    font-style: italic;
    max-width: 860px;
}
.cta-text {
    font-size: 28px;
    font-weight: 700;
    margin-top: 28px;
    max-width: 860px;
    line-height: 1.4;
}
@page { size: 1080px 1080px; margin: 0; }
"""


def _slide_html(slide: dict, slide_index: int, total: int) -> str:
    """Generate HTML for a single slide."""
    stype = slide.get("type", "deep_dive")
    colors = SLIDE_COLORS.get(stype, SLIDE_COLORS["deep_dive"])
    bg = colors["bg"]
    accent = colors["accent"]
    text_color = colors["text"]
    sub_color = colors["sub"]

    slide_num_html = f'<div class="slide-number" style="color:{sub_color}">{slide_index}/{total}</div>'
    brand_html = f'<div class="brand-tag" style="color:{sub_color}">BAESS.APP</div>'
    accent_bar = f'<div class="accent-bar" style="background:{accent}"></div>'

    if stype == "cover":
        emoji = slide.get("emoji", "")
        headline = slide.get("headline", "")
        subheadline = slide.get("subheadline", "")
        inner = f"""
        {accent_bar}
        <span class="emoji">{emoji}</span>
        <div class="headline" style="color:{text_color}">{headline}</div>
        <div class="subheadline" style="color:{sub_color}">{subheadline}</div>
        """

    elif stype in ("problem", "deep_dive"):
        headline = slide.get("headline", "")
        body = slide.get("body", "")
        stat = slide.get("stat") or slide.get("formula_or_rule", "")
        stat_html = ""
        if stat:
            stat_html = f'<div class="formula-box" style="border-color:{accent};background:{accent}22;color:{sub_color}">{stat}</div>'
        inner = f"""
        {accent_bar}
        <div class="headline" style="color:{text_color};font-size:42px">{headline}</div>
        <div class="body-text" style="color:{sub_color};margin-top:24px">{body}</div>
        {stat_html}
        """

    elif stype == "solution":
        headline = slide.get("headline", "")
        body = slide.get("body", "")
        baess = slide.get("baess_tie_in", "")
        baess_html = ""
        if baess:
            baess_html = f'<div class="stat-box" style="background:{accent}22;color:{accent};border:1px solid {accent}55">{baess}</div>'
        inner = f"""
        {accent_bar}
        <div class="headline" style="color:{text_color};font-size:42px">{headline}</div>
        <div class="body-text" style="color:{sub_color};margin-top:24px">{body}</div>
        {baess_html}
        """

    elif stype == "cta":
        headline = slide.get("headline", "")
        body = slide.get("body", "")
        cta = slide.get("cta", "Follow BAESS.APP for more solar insights")
        inner = f"""
        {accent_bar}
        <div class="headline" style="color:{colors['accent']};font-size:46px">{headline}</div>
        <div class="subheadline" style="color:{text_color};margin-top:20px">{body}</div>
        <div class="cta-text" style="color:{colors['sub']}">{cta}</div>
        """
    else:
        inner = f'<div class="headline" style="color:{text_color}">{slide.get("headline","")}</div>'

    return f"""
    <div class="slide" style="background:{bg}">
        {slide_num_html}
        {inner}
        {brand_html}
    </div>
    """


def render_carousel_to_pdf(content: dict) -> Optional[bytes]:
    """
    Render carousel slides to PDF bytes using WeasyPrint.
    Returns PDF bytes or None if WeasyPrint is unavailable.
    """
    slides = content.get("slides", [])
    if not slides:
        return None

    total = len(slides)
    slides_html = "".join(
        _slide_html(slide, i + 1, total) for i, slide in enumerate(slides)
    )

    full_html = f"""<!DOCTYPE html>
<html><head>
<meta charset="UTF-8">
<style>{SLIDE_CSS}</style>
</head><body>
{slides_html}
</body></html>"""

    try:
        from weasyprint import HTML
        pdf_bytes = HTML(string=full_html).write_pdf()
        return pdf_bytes
    except ImportError:
        return None
    except Exception:
        return None


def render_carousel_to_html(content: dict) -> str:
    """
    Render carousel slides as HTML string (for preview in Streamlit).
    Each slide is shown stacked vertically at reduced size.
    """
    slides = content.get("slides", [])
    if not slides:
        return "<p>No slides to preview.</p>"

    total = len(slides)
    slides_html = "".join(
        _slide_html(slide, i + 1, total) for i, slide in enumerate(slides)
    )

    return f"""
    <html><head>
    <style>
    {SLIDE_CSS}
    body {{ background: #F1F5F9; padding: 20px; }}
    .slide {{
        transform: scale(0.35);
        transform-origin: top left;
        margin-bottom: -700px;
        display: inline-block;
    }}
    </style>
    </head><body>
    {slides_html}
    </body></html>
    """


def get_slide_preview_data(content: dict) -> list:
    """
    Return list of slide data dicts for Streamlit rendering
    (used when WeasyPrint is not available).
    """
    slides = content.get("slides", [])
    previews = []
    for i, slide in enumerate(slides):
        stype = slide.get("type", "deep_dive")
        colors = SLIDE_COLORS.get(stype, SLIDE_COLORS["deep_dive"])
        previews.append({
            "number": i + 1,
            "type": stype,
            "headline": slide.get("headline", ""),
            "body": slide.get("body", slide.get("subheadline", "")),
            "extra": slide.get("formula_or_rule") or slide.get("baess_tie_in") or slide.get("cta", ""),
            "bg_color": colors["bg"],
            "accent_color": colors["accent"],
            "text_color": colors["text"],
        })
    return previews
