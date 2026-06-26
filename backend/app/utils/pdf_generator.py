"""PDF generation utilities using ReportLab."""

import io
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

_BRAND_COLOR = colors.HexColor("#1a56db")
_LIGHT_BG = colors.HexColor("#f3f4f6")
_RED = colors.HexColor("#dc2626")
_GREEN = colors.HexColor("#16a34a")


def _base_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            "BrandTitle",
            parent=styles["Title"],
            textColor=_BRAND_COLOR,
            fontSize=18,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            "SubTitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.grey,
            spaceAfter=2,
        )
    )
    styles.add(
        ParagraphStyle(
            "FieldLabel",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.grey,
        )
    )
    styles.add(
        ParagraphStyle(
            "FieldValue",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.black,
        )
    )
    styles.add(
        ParagraphStyle(
            "TableHeader",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.white,
            alignment=TA_CENTER,
        )
    )
    styles.add(
        ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER,
        )
    )
    return styles


def _header_block(styles, title: str, subtitle: str, building_name: str) -> list:
    """Return a list of flowables forming the document header."""
    return [
        Paragraph(building_name, styles["BrandTitle"]),
        Paragraph(subtitle, styles["SubTitle"]),
        HRFlowable(width="100%", thickness=1, color=_BRAND_COLOR),
        Spacer(1, 6 * mm),
        Paragraph(title, styles["h2"]),
        Spacer(1, 4 * mm),
    ]


def _footer(styles) -> list:
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    return [
        Spacer(1, 8 * mm),
        HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey),
        Spacer(1, 2 * mm),
        Paragraph(f"Generated on {now} | Building Management System", styles["Footer"]),
    ]


# ---------------------------------------------------------------------------
# 1. Maintenance Receipt
# ---------------------------------------------------------------------------

def generate_maintenance_receipt(record: Dict[str, Any]) -> io.BytesIO:
    """Generate a maintenance payment receipt PDF.

    Args:
        record: Dict with keys: receipt_no, flat_number, building_name, member_name,
                month, year, amount, gst_amount, penalty_amount, total_amount,
                paid_date, payment_mode, transaction_ref, maintenance_type.

    Returns:
        :class:`io.BytesIO` buffer containing the PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = _base_styles()
    story: List[Any] = []

    building_name = record.get("building_name", "Building Management System")
    story.extend(
        _header_block(
            styles,
            title="MAINTENANCE RECEIPT",
            subtitle="Official Payment Receipt",
            building_name=building_name,
        )
    )

    # Meta row
    meta_data = [
        [
            Paragraph("Receipt No:", styles["FieldLabel"]),
            Paragraph(str(record.get("receipt_no", "-")), styles["FieldValue"]),
            Paragraph("Date:", styles["FieldLabel"]),
            Paragraph(str(record.get("paid_date", "-")), styles["FieldValue"]),
        ],
        [
            Paragraph("Flat No:", styles["FieldLabel"]),
            Paragraph(str(record.get("flat_number", "-")), styles["FieldValue"]),
            Paragraph("Period:", styles["FieldLabel"]),
            Paragraph(
                f"{record.get('month', '-'):02}/{record.get('year', '-')}",
                styles["FieldValue"],
            ),
        ],
        [
            Paragraph("Resident:", styles["FieldLabel"]),
            Paragraph(str(record.get("member_name", "-")), styles["FieldValue"]),
            Paragraph("Payment Mode:", styles["FieldLabel"]),
            Paragraph(str(record.get("payment_mode", "-")), styles["FieldValue"]),
        ],
    ]
    if record.get("transaction_ref"):
        meta_data.append(
            [
                Paragraph("Transaction Ref:", styles["FieldLabel"]),
                Paragraph(str(record["transaction_ref"]), styles["FieldValue"]),
                Paragraph("", styles["FieldLabel"]),
                Paragraph("", styles["FieldValue"]),
            ]
        )

    meta_table = Table(meta_data, colWidths=[3.5 * cm, 6 * cm, 3.5 * cm, 6 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
                ("BACKGROUND", (0, 0), (-1, -1), _LIGHT_BG),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(meta_table)
    story.append(Spacer(1, 6 * mm))

    # Charges breakdown
    charges = [
        [
            Paragraph("Description", styles["TableHeader"]),
            Paragraph("Amount (₹)", styles["TableHeader"]),
        ],
        [record.get("maintenance_type", "Monthly Maintenance"), f"₹{record.get('amount', 0):.2f}"],
        ["GST", f"₹{record.get('gst_amount', 0):.2f}"],
        ["Penalty / Late Charges", f"₹{record.get('penalty_amount', 0):.2f}"],
    ]
    charges_table = Table(charges, colWidths=[13 * cm, 5 * cm])
    charges_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _BRAND_COLOR),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, _LIGHT_BG]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(charges_table)
    story.append(Spacer(1, 2 * mm))

    # Total row
    total_data = [
        [
            Paragraph("<b>TOTAL PAID</b>", styles["Normal"]),
            Paragraph(
                f"<b>₹{record.get('total_amount', 0):.2f}</b>",
                ParagraphStyle("TotalRight", parent=styles["Normal"], alignment=TA_RIGHT),
            ),
        ]
    ]
    total_table = Table(total_data, colWidths=[13 * cm, 5 * cm])
    total_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), _GREEN),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(total_table)
    story.extend(_footer(styles))

    doc.build(story)
    buffer.seek(0)
    return buffer


# ---------------------------------------------------------------------------
# 2. Expense Report
# ---------------------------------------------------------------------------

def generate_expense_report(
    expenses: List[Dict[str, Any]],
    building_name: str,
    date_range: Optional[str] = None,
) -> io.BytesIO:
    """Generate an expense report PDF.

    Args:
        expenses:      List of expense dicts with keys: date, category, title,
                       vendor_name, payment_mode, amount, status.
        building_name: Name of the building.
        date_range:    Optional date range label (e.g. 'Jan 2025 – Mar 2025').

    Returns:
        :class:`io.BytesIO` buffer.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = _base_styles()
    story: List[Any] = []

    subtitle = f"Expense Report  |  {date_range}" if date_range else "Expense Report"
    story.extend(_header_block(styles, "EXPENSE REPORT", subtitle, building_name))

    # Table
    headers = ["Date", "Category", "Title", "Vendor", "Mode", "Status", "Amount (₹)"]
    header_row = [Paragraph(h, styles["TableHeader"]) for h in headers]
    rows = [header_row]

    total = 0.0
    for exp in expenses:
        amount = float(exp.get("amount", 0))
        total += amount
        rows.append(
            [
                str(exp.get("date", "-")),
                str(exp.get("category", "-")),
                str(exp.get("title", "-")),
                str(exp.get("vendor_name", "-")),
                str(exp.get("payment_mode", "-")),
                str(exp.get("status", "-")),
                f"₹{amount:.2f}",
            ]
        )

    rows.append(
        [
            Paragraph("<b>TOTAL</b>", styles["Normal"]),
            "",
            "",
            "",
            "",
            "",
            Paragraph(f"<b>₹{total:.2f}</b>", styles["Normal"]),
        ]
    )

    col_widths = [2.5 * cm, 2.5 * cm, 4 * cm, 3 * cm, 2 * cm, 2 * cm, 2.5 * cm]
    table = Table(rows, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _BRAND_COLOR),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (6, 0), (6, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, _LIGHT_BG]),
                ("BACKGROUND", (0, -1), (-1, -1), _GREEN),
                ("TEXTCOLOR", (0, -1), (-1, -1), colors.white),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(table)
    story.extend(_footer(styles))

    doc.build(story)
    buffer.seek(0)
    return buffer


# ---------------------------------------------------------------------------
# 3. Maintenance Collection Report
# ---------------------------------------------------------------------------

def generate_maintenance_collection_report(
    records: List[Dict[str, Any]],
    building_name: str,
    month: int,
    year: int,
) -> io.BytesIO:
    """Generate a monthly maintenance collection report PDF.

    Args:
        records:       List of maintenance record dicts with keys: flat_number,
                       member_name, amount, total_amount, status, paid_date,
                       payment_mode, receipt_no.
        building_name: Name of the building.
        month:         Report month (1–12).
        year:          Report year.

    Returns:
        :class:`io.BytesIO` buffer.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = _base_styles()
    story: List[Any] = []

    month_name = date(year, month, 1).strftime("%B %Y")
    story.extend(
        _header_block(
            styles,
            title=f"MAINTENANCE COLLECTION – {month_name}",
            subtitle="Monthly Collection Summary",
            building_name=building_name,
        )
    )

    # Summary stats
    total_due = sum(float(r.get("total_amount", 0)) for r in records)
    total_collected = sum(
        float(r.get("total_amount", 0))
        for r in records
        if r.get("status") == "PAID"
    )
    pending_count = sum(1 for r in records if r.get("status") in ("PENDING", "OVERDUE"))

    summary_data = [
        ["Total Flats", "Total Due (₹)", "Collected (₹)", "Pending Flats"],
        [
            str(len(records)),
            f"₹{total_due:.2f}",
            f"₹{total_collected:.2f}",
            str(pending_count),
        ],
    ]
    summary_table = Table(summary_data, colWidths=[4.5 * cm, 4.5 * cm, 4.5 * cm, 4.5 * cm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _BRAND_COLOR),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 12),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("BACKGROUND", (0, 1), (-1, 1), _LIGHT_BG),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 6 * mm))

    # Detail table
    headers = ["Flat", "Resident", "Amount (₹)", "Status", "Paid On", "Mode", "Receipt No"]
    header_row = [Paragraph(h, styles["TableHeader"]) for h in headers]
    rows = [header_row]

    for r in records:
        status = str(r.get("status", "-"))
        status_color = _GREEN if status == "PAID" else _RED
        rows.append(
            [
                str(r.get("flat_number", "-")),
                str(r.get("member_name", "-")),
                f"₹{float(r.get('total_amount', 0)):.2f}",
                Paragraph(
                    f'<font color="{status_color.hexval()}">{status}</font>',
                    styles["Normal"],
                ),
                str(r.get("paid_date", "-")),
                str(r.get("payment_mode", "-")),
                str(r.get("receipt_no", "-")),
            ]
        )

    col_widths = [2 * cm, 4 * cm, 3 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 3 * cm]
    table = Table(rows, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _BRAND_COLOR),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, _LIGHT_BG]),
                ("PADDING", (0, 0), (-1, -1), 5),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(table)
    story.extend(_footer(styles))

    doc.build(story)
    buffer.seek(0)
    return buffer
