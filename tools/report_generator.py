
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from tools.research_gap import analyze_research_gaps
from tools.research_insights import generate_research_insights
from tools.citation_analysis import analyze_citations

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)


def generate_pdf_report(query, result):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        fontSize=21
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1F618D"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = styles["BodyText"]

    story = []

    research_data = result.get("result") or {}
    papers = research_data.get("papers", [])

    insights = generate_research_insights(papers)
    gap_analysis = analyze_research_gaps(papers)
    citation_stats = analyze_citations(papers)

    reflection = result.get("reflection") or {}
    validation = result.get("validation") or {}

    # Report Title
    story.append(
        Paragraph("ResearchPilot AI", title_style)
    )

    story.append(
        Paragraph("Academic Research Report", body_style)
    )

    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", color=colors.grey))

    # 1. Research Information
    story.append(
        Paragraph("Research Information", heading_style)
    )

    story.append(
        Paragraph(
            f"<b>Research Topic:</b> {escape(str(query))}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Report Date:</b> {datetime.now().strftime('%d %B %Y')}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Papers Found:</b> {len(papers)}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Research Status:</b> "
            f"{'Success' if result.get('success') else 'Needs Review'}",
            body_style
        )
    )

    # 2. Reflection & Validation
    story.append(
        Paragraph("Reflection & Validation", heading_style)
    )

    story.append(
        Paragraph(
            f"<b>Reflection:</b> "
            f"{'Passed' if reflection.get('passed') else 'Needs Review'}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Valid Sources:</b> "
            f"{validation.get('valid_count', 'Not available')}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Incomplete Sources:</b> "
            f"{validation.get('invalid_count', 'Not available')}",
            body_style
        )
    )

    # 3. Research Summary
    story.append(
        Paragraph("Research Summary", heading_style)
    )

    summary_text = escape(
        str(insights.get("summary", "Summary unavailable"))
    )

    story.append(
        Paragraph(summary_text, body_style)
    )

    # 4. Key Findings
    story.append(
        Paragraph("Key Findings", heading_style)
    )

    key_findings = insights.get("key_findings", [])

    if key_findings:
        for finding in key_findings:
            story.append(
                Paragraph(
                    f"• {escape(str(finding))}",
                    body_style
                )
            )
    else:
        story.append(
            Paragraph("No key findings identified.", body_style)
        )

    # 5. Research Limitations
    story.append(
        Paragraph("Research Limitations", heading_style)
    )

    for limitation in insights.get("limitations", []):
        story.append(
            Paragraph(
                f"• {escape(str(limitation))}",
                body_style
            )
        )

    # 6. Research Gap Analysis
    story.append(
        Paragraph("Research Gap Analysis", heading_style)
    )

    story.append(
        Paragraph("<b>Identified Research Gaps:</b>", body_style)
    )

    for gap in gap_analysis["research_gaps"]:
        story.append(
            Paragraph(
                f"• {escape(str(gap))}",
                body_style
            )
        )

    story.append(
        Paragraph("<b>Future Research Directions:</b>", body_style)
    )

    for direction in gap_analysis["future_directions"]:
        story.append(
            Paragraph(
                f"• {escape(str(direction))}",
                body_style
            )
        )

    story.append(
        Paragraph("<b>Supporting Evidence:</b>", body_style)
    )

    if gap_analysis["evidence"]:
        for item in gap_analysis["evidence"]:

            paper_title = escape(str(item["paper"]))

            mentioned = escape(
                ", ".join(item["mentioned_areas"])
            )

            story.append(
                Paragraph(
                    f"• <b>{paper_title}</b>: {mentioned}",
                    body_style
                )
            )
    else:
        story.append(
            Paragraph(
                "No explicit limitation evidence was detected in the retrieved abstracts.",
                body_style
            )
        )

    story.append(Spacer(1, 10))

    # 7. Citation Insights
    story.append(
        Paragraph("Citation Insights", heading_style)
    )

    story.append(
        Paragraph(
            f"<b>Total Citations:</b> {citation_stats['total_citations']}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Average Citations:</b> {citation_stats['average_citations']}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Highest Citations:</b> {citation_stats['highest_citations']}",
            body_style
        )
    )

    story.append(
        Paragraph("<b>Top Cited Papers:</b>", body_style)
    )

    for paper in citation_stats["top_papers"]:

        paper_title = escape(
            str(paper.get("title", "Untitled"))
        )

        citations = paper["citations"]

        story.append(
            Paragraph(
                f"• {paper_title} — {citations} citations",
                body_style
            )
        )

    # 8. Retrieved Research Papers
    story.append(
        Paragraph("Retrieved Research Papers", heading_style)
    )

    for index, paper in enumerate(papers, start=1):

        title = escape(
            str(paper.get("title") or "Title unavailable")
        )

        authors = paper.get("authors") or []

        authors_text = escape(
            ", ".join(authors) if authors else "Not available"
        )

        year = escape(
            str(paper.get("year") or "Not available")
        )

        citations = escape(
            str(paper.get("citations", 0))
        )

        story.append(
            Paragraph(f"<b>{index}. {title}</b>", body_style)
        )

        story.append(
            Paragraph(f"<b>Authors:</b> {authors_text}", body_style)
        )

        story.append(
            Paragraph(f"<b>Publication Year:</b> {year}", body_style)
        )

        story.append(
            Paragraph(f"<b>Citations:</b> {citations}", body_style)
        )

        doi = paper.get("doi")

        if doi:
            doi_url = escape(str(doi))

            story.append(
                Paragraph(
                    f"<b>DOI:</b> {doi_url}",
                    body_style
                )
            )

        openalex_id = paper.get("openalex_id")

        if openalex_id:
            openalex_url = escape(str(openalex_id))

            story.append(
                Paragraph(
                    f"<b>OpenAlex:</b> {openalex_url}",
                    body_style
                )
            )

        story.append(Spacer(1, 12))

    # Footer
    story.append(HRFlowable(width="100%", color=colors.grey))
    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Generated by ResearchPilot AI",
            styles["Italic"]
        )
    )

    doc.build(story)

    return buffer.getvalue()
