"""
Collected text (posts, articles, author names, report titles) reaches PDFs. ReportLab parses Paragraph text as
markup, so unescaped text could add tags: <img src=...> makes the server fetch a URL (SSRF), and unbalanced tags
crash the PDF. These tests feed hostile text through every renderer and require a PDF with no network access.
"""
from unittest import mock

from django.test import SimpleTestCase

from reporting.pdf_generator import generate_pdf

FETCH = '<img src="http://127.0.0.1:9/pixel.png" width="10" height="10"/>'
BROKEN = "<br/>line <i>unclosed & <para> <font size=99>big"


def hostile_content(template):
    return {
        "title": f"<b>{BROKEN}",
        "_metadata": {"template": template, "generated_by": f"{FETCH}@example.org"},
        "top_posts": [{"platform": "twitter", "author": FETCH, "content": BROKEN, "engagement": 3}],
        "narratives": {
            "dominant_narratives": [BROKEN, {"narrative": FETCH}],
            "themes": [{"theme": FETCH, "prevalence": BROKEN}, BROKEN],
        },
        "summary": {"dominant_sentiment": FETCH, "ai_summary": BROKEN},
        "period": {"start_date": FETCH, "end_date": BROKEN, "days": 7},
        "notes": [BROKEN, FETCH],
        "free_text": FETCH,
    }


class PdfMarkupInjectionTests(SimpleTestCase):
    def test_hostile_text_renders_as_text_for_every_template(self):
        for template in ("session_summary", "signal_analysis", "sentiment_report", "trend_report", "other"):
            with self.subTest(template=template), \
                    mock.patch("urllib.request.urlopen", side_effect=AssertionError("PDF tried to fetch a URL")):
                pdf = generate_pdf(hostile_content(template))
                self.assertTrue(pdf.startswith(b"%PDF"))
