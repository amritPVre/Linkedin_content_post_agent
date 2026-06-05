"""
Infographic Renderer for BAESS.APP LinkedIn Posts
Converts Claude-generated infographic JSON into styled HTML
for display and download as PNG.
"""

from typing import Optional


INFOGRAPHIC_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: 'Arial', 'Helvetica Neue', sans-serif;
    background: #0F172A;
    width: 1080px;
    min-height: 1080px;
}
.infographic {
    width: 1080px;
    min-height: 1080px;
    background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
    padding: 60px;
    display: flex;
    flex-direction: column;
}
.header {
    border-bottom: 2px solid #F59E0B;
    padding-bottom: 28px;
    margin-bottom: 40px;
}
.brand { color: #F59E0B; font-size: 14px; font-weight: 700; letter-spacing: 3px; margin-bottom: 16px; }
.title { color: #FFFFFF; font-size: 44px; font-weight: 800; line-height: 1.15; margin-bottom: 12px; }
.subtitle { color: #94A3B8; font-size: 20px; font-weight: 400; }
.key-stat-box {
    background: #F59E0B;
    border-radius: 16px;
    padding: 28px 36px;
    margin-bottom: 36px;
    display: flex;
    align-items: center;
    gap: 20px;
}
.key-stat-label { color: #0F172A; font-size: 14px; font-weight: 700; letter-spacing: 2px; opacity: 0.7; }
.key-stat-value { color: #0F172A; font-size: 32px; font-weight: 800; line-height: 1.2; }
.sections-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    flex: 1;
}
.section-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 28px 24px;
}
.section-heading {
    color: #38BDF8;
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 1px solid rgba(56,189,248,0.3);
}
.data-point {
    color: #E2E8F0;
    font-size: 16px;
    line-height: 1.5;
    margin-bottom: 14px;
    padding-left: 16px;
    border-left: 2px solid #F59E0B;
}
.footer {
    margin-top: 32px;
    padding-top: 20px;
    border-top: 1px solid rgba(255,255,255,0.1);
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.footer-brand { color: #F59E0B; font-size: 16px; font-weight: 700; letter-spacing: 2px; }
.footer-source { color: #475569; font-size: 13px; }
"""


def render_infographic_to_html(content: dict) -> str:
    """
    Render infographic content dict to full HTML string.
    Used for preview in Streamlit and for PNG export.
    """
    infographic = content.get("infographic", {})
    if not infographic:
        return "<p style='color:white'>No infographic data.</p>"

    title = infographic.get("title", "")
    subtitle = infographic.get("subtitle", "")
    key_stat = infographic.get("key_stat", "")
    sections = infographic.get("sections", [])
    source = infographic.get("source_note", "BAESS.APP Analysis")
    footer = infographic.get("footer", "baess.app | Solar PV & BESS Engineering Platform")

    # Key stat box
    key_stat_html = ""
    if key_stat:
        key_stat_html = f"""
        <div class="key-stat-box">
            <div>
                <div class="key-stat-label">KEY INSIGHT</div>
                <div class="key-stat-value">{key_stat}</div>
            </div>
        </div>
        """

    # Section cards
    sections_html = ""
    for section in sections[:3]:
        heading = section.get("heading", "")
        data_points = section.get("data_points", [])
        points_html = "".join(
            f'<div class="data-point">{pt}</div>' for pt in data_points
        )
        sections_html += f"""
        <div class="section-card">
            <div class="section-heading">{heading}</div>
            {points_html}
        </div>
        """

    html = f"""<!DOCTYPE html>
<html><head>
<meta charset="UTF-8">
<style>{INFOGRAPHIC_CSS}</style>
</head><body>
<div class="infographic">
    <div class="header">
        <div class="brand">BAESS.APP</div>
        <div class="title">{title}</div>
        <div class="subtitle">{subtitle}</div>
    </div>
    {key_stat_html}
    <div class="sections-grid">
        {sections_html}
    </div>
    <div class="footer">
        <div class="footer-brand">{footer}</div>
        <div class="footer-source">Source: {source}</div>
    </div>
</div>
</body></html>"""

    return html


def render_infographic_to_png(content: dict) -> Optional[bytes]:
    """
    Render infographic HTML to PNG bytes using html2image.
    Returns None if html2image is unavailable.
    """
    html = render_infographic_to_html(content)
    try:
        from html2image import Html2Image
        import tempfile, os
        hti = Html2Image(size=(1080, 1080))
        with tempfile.TemporaryDirectory() as tmpdir:
            hti.output_path = tmpdir
            hti.screenshot(html_str=html, save_as="infographic.png", size=(1080, 1080))
            png_path = os.path.join(tmpdir, "infographic.png")
            if os.path.exists(png_path):
                with open(png_path, "rb") as f:
                    return f.read()
        return None
    except Exception:
        return None
