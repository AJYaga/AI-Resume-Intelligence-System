from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from datetime import datetime


def generate_report(candidate):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer
    )

    styles = getSampleStyleSheet()

    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading3"]
    )

    content = []

    content.append(
        Paragraph(
            "AI Candidate Screening Report",
            styles["Title"]
        )
    )

    content.append(
        Paragraph(
            "AI Resume Intelligence System",
            styles["Heading2"]
        )
    )

    content.append(
        Paragraph(
            f"Generated Date: {datetime.now().strftime('%Y-%m-%d')}",
            styles["Normal"]
        )
    )

    content.append(
        Spacer(1, 12)
    )

    content.append(
        Spacer(1, 12)
    )

    content.append(
        Paragraph(
            f"Candidate: {candidate['name']}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Match Score: {candidate['match_score']}%",
            styles["Normal"]
        )
    )

    if candidate["match_score"] >= 80:
        recommendation = "HIGH MATCH - Strong Candidate"

    elif candidate["match_score"] >= 60:
        recommendation = "MEDIUM MATCH - Moderate Candidate"

    else:
        recommendation = "LOW MATCH - Requires Skill Development"


    content.append(
        Paragraph(
            f"Recommendation: {recommendation}",
            styles["Heading3"]
        )
    )

    content.append(
        Spacer(1, 12)
    )

    content.append(
        Paragraph(
            "Matched Skills:",
            heading_style
        )
    )

    content.append(
        Paragraph(
            "<br/>".join(
                [
                    "✓ " + skill
                    for skill in candidate["matched_skills"]
                ]
            ),
            styles["Normal"]
        )
    )

    content.append(
        Spacer(1, 8)
    )

    content.append(
        Paragraph(
            "Missing Skills:",
            heading_style
        )
    )

    content.append(
        Paragraph(
            "<br/>".join(
                [
                    "✗ " + skill
                    for skill in candidate["missing_skills"]
                ]
            ),
            styles["Normal"]
        )
    )

    content.append(
        Spacer(1, 12)
    )

    content.append(
        Paragraph(
            "AI Recruiter Analysis:",
            heading_style
        )
    )

    for line in candidate["ai_analysis"].split("\n"):

        line = line.strip()

        if not line:
            continue

        # Remove markdown bold markers
        line = line.replace("**", "")

        if ":" in line and len(line) < 50:

            content.append(
                Paragraph(
                    line,
                    heading_style
                )
            )

        else:

            content.append(
                Paragraph(
                    line,
                    styles["Normal"]
                )
            )

        content.append(
            Spacer(1, 6)
        )

    doc.build(content)

    buffer.seek(0)

    return buffer.getvalue()