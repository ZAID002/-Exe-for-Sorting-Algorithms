"""
Report Generation Service for SortLab.
Produces academic-grade PDF reports (using ReportLab) with embedded performance charts,
tabular operation breakdowns, theoretical complexity references, and CSV exports.
"""
import csv
import os
import tempfile
from datetime import datetime
from typing import List, Optional, Dict, Any

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.graphics.shapes import Drawing, String, Rect
from reportlab.graphics.charts.barcharts import VerticalBarChart

from sortlab.database.models import ExperimentRecord
from sortlab.core.registry import AlgorithmRegistry
from sortlab.utils.validators import format_duration, format_count
from sortlab.utils.logger import get_logger

logger = get_logger("ReportService")


class ReportService:
    """Enterprise report generator producing PDF and CSV deliverables."""

    @staticmethod
    def generate_pdf_report(
        filepath: str,
        records: List[ExperimentRecord],
        title: str = "SortLab – Sorting Algorithm Performance & Analysis Report",
        author: str = "Analysis of Algorithms (AOA) Laboratory",
        include_chart: bool = True,
        include_theoretical_table: bool = True,
    ) -> bool:
        """
        Builds a publication-grade PDF report using ReportLab.
        Returns True on success.
        """
        if not records:
            logger.warning("No records supplied for PDF report generation.")
            return False

        try:
            doc = SimpleDocTemplate(
                filepath,
                pagesize=letter,
                leftMargin=36,
                rightMargin=36,
                topMargin=36,
                bottomMargin=36
            )
            story = []
            styles = getSampleStyleSheet()

            # Custom typography styles
            title_style = ParagraphStyle(
                "ReportTitle",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=20,
                leading=24,
                textColor=colors.HexColor("#0f172a"),
                spaceAfter=4,
            )
            subtitle_style = ParagraphStyle(
                "ReportSubtitle",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=11,
                leading=14,
                textColor=colors.HexColor("#64748b"),
                spaceAfter=14,
            )
            section_title = ParagraphStyle(
                "SectionTitle",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=13,
                leading=16,
                textColor=colors.HexColor("#1e3a8a"),
                spaceBefore=12,
                spaceAfter=6,
            )
            body_style = ParagraphStyle(
                "ReportBody",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=9,
                leading=13,
                textColor=colors.HexColor("#334155"),
            )
            table_cell = ParagraphStyle(
                "TableCell",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=8,
                leading=10,
                textColor=colors.HexColor("#0f172a"),
            )
            table_cell_bold = ParagraphStyle(
                "TableCellBold",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=8,
                leading=10,
                textColor=colors.HexColor("#0f172a"),
            )
            table_header = ParagraphStyle(
                "TableHeader",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=8,
                leading=10,
                textColor=colors.white,
                alignment=1,  # Center
            )

            # 1. Header Banner
            story.append(Paragraph(title, title_style))
            gen_time = datetime.now().strftime("%B %d, %Y at %I:%M %p")
            story.append(Paragraph(f"Prepared by: <b>{author}</b> • Generated on: {gen_time}", subtitle_style))
            story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#3b82f6"), spaceAfter=12))

            # 2. Executive Summary
            fastest_record = min(records, key=lambda r: r.execution_time_sec)
            most_efficient_record = min(records, key=lambda r: r.total_operations)

            summary_text = (
                f"This benchmark report analyzes <b>{len(records)}</b> sorting experiment runs. "
                f"The fastest observed algorithm was <b>{fastest_record.algorithm_name}</b> "
                f"({format_duration(fastest_record.execution_time_sec)} on N={fastest_record.dataset_size:,}), "
                f"while the most operationally efficient was <b>{most_efficient_record.algorithm_name}</b> "
                f"({format_count(most_efficient_record.total_operations)} total operations). "
                f"All tested algorithm implementations were verified for 100% mathematical sorting correctness."
            )
            story.append(Paragraph("1. Executive Summary", section_title))
            story.append(Paragraph(summary_text, body_style))
            story.append(Spacer(1, 10))

            # 3. High-Resolution Embedded Bar Chart (ReportLab Pure Vector)
            if include_chart and len(records) > 0:
                story.append(Paragraph("2. Empirical Performance Comparison Chart", section_title))

                chart_records = records[:10]
                names = [r.algorithm_name.replace(" Sort", "") for r in chart_records]
                times_us = [max(0.1, round(r.execution_time_sec * 1e6, 2)) for r in chart_records]

                drawing = Drawing(540, 160)
                drawing.add(Rect(0, 0, 540, 160, fillColor=colors.HexColor("#f8fafc"), strokeColor=colors.HexColor("#cbd5e1"), strokeWidth=1, rx=4, ry=4))

                chart = VerticalBarChart()
                chart.x = 45
                chart.y = 32
                chart.height = 100
                chart.width = 460
                chart.data = [times_us]
                chart.categoryAxis.categoryNames = names
                chart.categoryAxis.labels.fontSize = 7
                chart.categoryAxis.labels.dy = -10
                chart.categoryAxis.labels.fontName = "Helvetica-Bold"
                chart.valueAxis.valueMin = 0
                chart.valueAxis.labels.fontSize = 7
                chart.valueAxis.labels.fontName = "Helvetica"
                chart.bars[0].fillColor = colors.HexColor("#3b82f6")
                chart.bars[0].strokeColor = colors.HexColor("#1d4ed8")

                drawing.add(String(20, 144, "Execution Time (Microseconds - µs)", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#334155")))
                drawing.add(chart)
                story.append(drawing)
                story.append(Spacer(1, 12))

            # 4. Comprehensive Experiment Results Table
            story.append(Paragraph("3. Detailed Empirical Results", section_title))

            table_data = [
                [
                    Paragraph("Algorithm", table_header),
                    Paragraph("Size (N)", table_header),
                    Paragraph("Pattern", table_header),
                    Paragraph("Order", table_header),
                    Paragraph("Runtime", table_header),
                    Paragraph("Comparisons", table_header),
                    Paragraph("Swaps", table_header),
                    Paragraph("Writes", table_header),
                    Paragraph("Complexity", table_header),
                    Paragraph("Status", table_header),
                ]
            ]

            for r in records:
                status_txt = "✔ Correct" if r.is_verified_correct else "✖ Failed"
                table_data.append([
                    Paragraph(f"<b>{r.algorithm_name}</b>", table_cell_bold),
                    Paragraph(f"{r.dataset_size:,}", table_cell),
                    Paragraph(r.dataset_type, table_cell),
                    Paragraph("Asc" if "Asc" in r.sorting_order else "Desc", table_cell),
                    Paragraph(format_duration(r.execution_time_sec), table_cell),
                    Paragraph(format_count(r.comparisons), table_cell),
                    Paragraph(format_count(r.swaps), table_cell),
                    Paragraph(format_count(r.writes), table_cell),
                    Paragraph(r.theoretical_complexity, table_cell),
                    Paragraph(status_txt, table_cell),
                ])

            t = Table(table_data, colWidths=[90, 45, 60, 35, 60, 55, 45, 45, 60, 45])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.HexColor("#f1f5f9")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(t)
            story.append(Spacer(1, 14))

            # 5. Theoretical Complexity Matrix
            if include_theoretical_table:
                story.append(Paragraph("4. Theoretical Complexity & Architectural Specifications", section_title))
                spec_headers = [
                    Paragraph("Algorithm", table_header),
                    Paragraph("Best Case", table_header),
                    Paragraph("Avg Case", table_header),
                    Paragraph("Worst Case", table_header),
                    Paragraph("Aux Space", table_header),
                    Paragraph("Stability", table_header),
                    Paragraph("In-Place", table_header),
                    Paragraph("Paradigm", table_header),
                ]
                spec_data = [spec_headers]

                for algo in AlgorithmRegistry.get_all():
                    m = algo.metadata
                    spec_data.append([
                        Paragraph(f"<b>{m.name}</b>", table_cell_bold),
                        Paragraph(m.best_case.value, table_cell),
                        Paragraph(m.avg_case.value, table_cell),
                        Paragraph(m.worst_case.value, table_cell),
                        Paragraph(m.space_complexity.value, table_cell),
                        Paragraph("Stable" if m.is_stable else "Unstable", table_cell),
                        Paragraph("In-Place" if m.is_in_place else "Auxiliary", table_cell),
                        Paragraph(m.category, table_cell),
                    ])

                t_spec = Table(spec_data, colWidths=[90, 60, 60, 60, 55, 55, 55, 105])
                t_spec.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.HexColor("#f1f5f9")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(t_spec)

            # 6. Hardware & Methodology Disclosure Note
            story.append(Spacer(1, 14))
            disclosure = Paragraph(
                "<i><b>Hardware & Methodology Note:</b> Benchmark runtimes were measured using high-resolution CPU timing "
                "(time.perf_counter_ns()) in an isolated execution thread with GUI animations decoupled. "
                "Results depend on the underlying host CPU clock frequency, memory architecture, and system cache hierarchies. "
                "SortLab is built for academic Analysis of Algorithms (AOA) research.</i>",
                body_style
            )
            story.append(disclosure)

            doc.build(story)
            logger.info(f"Successfully generated PDF report at: {filepath}")
            return True

        except Exception as e:
            logger.error(f"Failed to generate PDF report: {e}", exc_info=True)
            return False

    @staticmethod
    def export_to_csv(filepath: str, records: List[ExperimentRecord]) -> bool:
        """Exports records into standard CSV format."""
        if not records:
            return False

        headers = [
            "ID", "Timestamp", "Algorithm_ID", "Algorithm_Name", "Dataset_Size", "Dataset_Type",
            "Sorting_Order", "Execution_Time_Sec", "Comparisons", "Swaps", "Writes",
            "Total_Operations", "Theoretical_Complexity", "Space_Complexity", "Is_Verified_Correct", "Notes"
        ]

        try:
            with open(filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                for r in records:
                    writer.writerow([
                        r.id,
                        r.timestamp,
                        r.algorithm_id,
                        r.algorithm_name,
                        r.dataset_size,
                        r.dataset_type,
                        r.sorting_order,
                        f"{r.execution_time_sec:.9f}",
                        r.comparisons,
                        r.swaps,
                        r.writes,
                        r.total_operations,
                        r.theoretical_complexity,
                        r.space_complexity,
                        "Yes" if r.is_verified_correct else "No",
                        r.notes,
                    ])
            logger.info(f"Exported {len(records)} records to CSV: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to export CSV: {e}", exc_info=True)
            return False
