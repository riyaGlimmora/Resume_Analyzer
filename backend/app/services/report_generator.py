import io
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

INK = HexColor("#12151C")
SIGNAL = HexColor("#2E8E93")  # slightly darkened cyan for print legibility on white
GAP = HexColor("#B9822F")  # darkened amber for print legibility
MUTED = HexColor("#555555")


def _build_styles():
    styles = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("ReportTitle", parent=styles["Title"], fontSize=20, textColor=INK, spaceAfter=2, alignment=TA_LEFT),
        "subtitle": ParagraphStyle("ReportSubtitle", parent=styles["Normal"], fontSize=10, textColor=MUTED, spaceAfter=18),
        "section": ParagraphStyle("Section", parent=styles["Heading2"], fontSize=13, textColor=INK, spaceBefore=16, spaceAfter=6),
        "body": ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=15, spaceAfter=6),
        "bullet": ParagraphStyle("Bullet", parent=styles["Normal"], fontSize=10, leading=15, leftIndent=14, spaceAfter=3),
        "score": ParagraphStyle("Score", parent=styles["Normal"], fontSize=32, textColor=SIGNAL, fontName="Helvetica-Bold"),
        "score_label": ParagraphStyle("ScoreLabel", parent=styles["Normal"], fontSize=9, textColor=MUTED),
        "q_meta": ParagraphStyle("QMeta", parent=styles["Normal"], fontSize=8, textColor=MUTED, spaceAfter=2),
    }


def generate_analysis_report_pdf(resume_filename: str, analysis, interview) -> bytes:
    """
    Builds a downloadable PDF summarizing a resume's AI analysis and, if
    available, its interview question set. Returns raw PDF bytes so the
    caller can stream them directly in an HTTP response without touching disk.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
    )
    s = _build_styles()
    story = []

    story.append(Paragraph("Resume Analysis Report", s["title"]))
    story.append(Paragraph(f"Source file: {escape(resume_filename)}", s["subtitle"]))

    divider = Table([[""]], colWidths=[6.5 * inch], rowHeights=[1])
    divider.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.75, HexColor("#DDDDDD"))]))
    story.append(divider)
    story.append(Spacer(1, 14))

    # Score block
    story.append(Paragraph(str(analysis.resume_score), s["score"]))
    story.append(Spacer(1, 2))
    story.append(Paragraph("RESUME SCORE / 100", s["score_label"]))
    story.append(Spacer(1, 14))

    story.append(Paragraph("Experience Summary", s["section"]))
    story.append(Paragraph(escape(analysis.experience_summary or "—"), s["body"]))

    if getattr(analysis, "ats_score", None) is not None:
        story.append(Paragraph("ATS Compatibility", s["section"]))
        story.append(Paragraph(f"ATS Score: {analysis.ats_score} / 100", s["body"]))
        for note in getattr(analysis, "ats_notes", []) or []:
            story.append(Paragraph(f"• {escape(note)}", s["bullet"]))

    story.append(Paragraph("Skills Identified", s["section"]))
    story.append(Paragraph(escape(", ".join(analysis.extracted_skills) or "—"), s["body"]))

    if analysis.missing_skills:
        story.append(Paragraph("Suggested Learning Areas", s["section"]))
        story.append(Paragraph(escape(", ".join(analysis.missing_skills)), s["body"]))

    story.append(Paragraph("Strengths", s["section"]))
    for item in analysis.strengths:
        story.append(Paragraph(f"• {escape(item)}", s["bullet"]))

    story.append(Paragraph("Suggested Improvements", s["section"]))
    for item in analysis.suggested_improvements:
        story.append(Paragraph(f"• {escape(item)}", s["bullet"]))

    if interview and interview.questions:
        story.append(Paragraph(f"Interview Prep — {escape(interview.target_role)}", s["section"]))
        for i, q in enumerate(interview.questions, start=1):
            # q.difficulty may be a plain string or an Enum member depending on
            # the caller; .value handles the Enum case, str(...) covers both
            difficulty_label = getattr(q.difficulty, "value", q.difficulty)
            story.append(Paragraph(
                f"{i}. [{escape(str(difficulty_label))}] {escape(q.category)}",
                s["q_meta"]
            ))
            story.append(Paragraph(escape(q.question), s["body"]))
            if q.model_answer_or_hint:
                story.append(Paragraph(f"<i>Hint/model answer:</i> {escape(q.model_answer_or_hint)}", s["bullet"]))
            story.append(Spacer(1, 4))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
