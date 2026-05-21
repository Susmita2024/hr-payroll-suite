import logging
import os
import calendar

from celery import shared_task
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def generate_payslip_pdf(self, payroll_id):
    from apps.payroll.models import Payroll

    logger.info(f'Starting payslip generation for payroll {payroll_id}')
    try:
        payroll = Payroll.objects.select_related(
            'employee__user', 'employee__department', 'employee__position'
        ).get(id=payroll_id)

        payslips_dir = os.path.join(settings.MEDIA_ROOT, 'payslips')
        os.makedirs(payslips_dir, exist_ok=True)

        filename = (
            f'payslip_{payroll.employee.employee_id}'
            f'_{payroll.year}_{payroll.month:02d}.pdf'
        )
        pdf_path = os.path.join(payslips_dir, filename)

        _build_pdf(payroll, pdf_path)

        payroll.pdf_file = f'payslips/{filename}'
        payroll.save(update_fields=['pdf_file'])

        logger.info(f'Payslip generated successfully for payroll {payroll_id}: {pdf_path}')
        return f'Payslip generated: {pdf_path}'

    except Exception as e:
        logger.error(f'Error generating payslip for payroll {payroll_id}: {str(e)}')
        raise


def _build_pdf(payroll, pdf_path):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    BRAND_BLUE = colors.HexColor('#1a56db')
    BRAND_RED  = colors.HexColor('#dc2626')
    LIGHT_GRAY = colors.HexColor('#f9fafb')
    BORDER     = colors.HexColor('#e5e7eb')
    DARK       = colors.HexColor('#111827')
    MUTED      = colors.HexColor('#6b7280')

    PAGE_W = 170 * mm
    COL_LABEL = 42 * mm
    COL_VALUE = 50 * mm
    COL_L2    = 35 * mm
    COL_V2    = 43 * mm
    COL_DESC  = 145 * mm
    COL_AMT   = 25 * mm

    doc = SimpleDocTemplate(
        pdf_path, pagesize=A4,
        topMargin=18 * mm, bottomMargin=18 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
    )
    styles = getSampleStyleSheet()

    def _para(text, size=9, bold=False, color=DARK, align=TA_CENTER):
        return Paragraph(text, ParagraphStyle(
            '_p',
            parent=styles['Normal'],
            fontSize=size,
            fontName='Helvetica-Bold' if bold else 'Helvetica',
            textColor=color,
            alignment=align,
        ))

    def _section_header(title, bg=BRAND_BLUE):
        t = Table([[title]], colWidths=[PAGE_W])
        t.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), bg),
            ('TEXTCOLOR',     (0, 0), (-1, -1), colors.white),
            ('FONTNAME',      (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE',      (0, 0), (-1, -1), 9),
            ('LEFTPADDING',   (0, 0), (-1, -1), 8),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
            ('TOPPADDING',    (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        return t

    def _data_table(rows, col_widths):
        t = Table(rows, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('FONTNAME',      (0, 0), (-1,  0), 'Helvetica-Bold'),
            ('FONTNAME',      (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE',      (0, 0), (-1, -1), 9),
            ('TEXTCOLOR',     (0, 0), (-1, -1), DARK),
            ('ALIGN',         (1, 0), ( 1, -1), 'RIGHT'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, colors.white]),
            ('GRID',          (0, 0), (-1, -1), 0.3, BORDER),
            ('TOPPADDING',    (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING',   (0, 0), (-1, -1), 8),
            ('RIGHTPADDING',  (1, 0), ( 1, -1), 8),
        ]))
        return t

    emp = payroll.employee
    dept     = emp.department.name     if emp.department else '—'
    position = emp.position.title      if emp.position   else '—'
    month_name = calendar.month_name[payroll.month]

    story = []

    # ── Header ─────────────────────────────────────────────────────────────
    story.append(_para('HR PAYROLL SUITE', size=18, bold=True, color=BRAND_BLUE))
    story.append(Spacer(1, 2 * mm))
    story.append(_para('PAYSLIP', size=13, bold=True, color=DARK))
    story.append(_para(f'{month_name} {payroll.year}', size=9, color=MUTED))
    story.append(Spacer(1, 4 * mm))
    story.append(HRFlowable(width=PAGE_W, thickness=1.5, color=BRAND_BLUE))
    story.append(Spacer(1, 5 * mm))

    # ── Employee info ───────────────────────────────────────────────────────
    story.append(_section_header('EMPLOYEE INFORMATION'))
    emp_rows = [
        ['Employee Name', emp.user.get_full_name(), 'Employee ID', emp.employee_id],
        ['Department',    dept,                      'Position',    position],
        ['Hire Date',     str(emp.hire_date),        'Status',      emp.get_status_display()],
    ]
    emp_table = Table(emp_rows, colWidths=[COL_LABEL, COL_VALUE, COL_L2, COL_V2])
    emp_table.setStyle(TableStyle([
        ('FONTNAME',       (0, 0), (-1, -1), 'Helvetica'),
        ('FONTNAME',       (0, 0), ( 0, -1), 'Helvetica-Bold'),
        ('FONTNAME',       (2, 0), ( 2, -1), 'Helvetica-Bold'),
        ('FONTSIZE',       (0, 0), (-1, -1), 8.5),
        ('TEXTCOLOR',      (0, 0), (-1, -1), DARK),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [LIGHT_GRAY, colors.white]),
        ('GRID',           (0, 0), (-1, -1), 0.3, BORDER),
        ('TOPPADDING',     (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING',  (0, 0), (-1, -1), 4),
        ('LEFTPADDING',    (0, 0), (-1, -1), 7),
    ]))
    story.append(emp_table)
    story.append(Spacer(1, 5 * mm))

    # ── Earnings ────────────────────────────────────────────────────────────
    story.append(_section_header('EARNINGS'))
    story.append(_data_table(
        [
            ['Description',  'Amount'],
            ['Base Salary',  f'${payroll.base_salary:,.2f}'],
        ],
        [COL_DESC, COL_AMT],
    ))
    story.append(Spacer(1, 4 * mm))

    # ── Deductions ──────────────────────────────────────────────────────────
    story.append(_section_header('DEDUCTIONS', bg=BRAND_RED))
    story.append(_data_table(
        [
            ['Description',       'Amount'],
            ['Total Deductions',  f'${payroll.deductions:,.2f}'],
        ],
        [COL_DESC, COL_AMT],
    ))
    story.append(Spacer(1, 5 * mm))

    # ── Net salary ──────────────────────────────────────────────────────────
    net_table = Table(
        [['NET SALARY', f'${payroll.net_salary:,.2f}']],
        colWidths=[COL_DESC, COL_AMT],
    )
    net_table.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), BRAND_BLUE),
        ('TEXTCOLOR',     (0, 0), (-1, -1), colors.white),
        ('FONTNAME',      (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, -1), 12),
        ('ALIGN',         (1, 0), ( 1, -1), 'RIGHT'),
        ('TOPPADDING',    (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING',   (0, 0), ( 0, -1), 8),
        ('RIGHTPADDING',  (1, 0), ( 1, -1), 8),
    ]))
    story.append(net_table)
    story.append(Spacer(1, 10 * mm))

    # ── Footer ──────────────────────────────────────────────────────────────
    story.append(HRFlowable(width=PAGE_W, thickness=0.5, color=MUTED))
    story.append(Spacer(1, 2 * mm))
    story.append(_para(
        'This is a system-generated document. No signature is required.',
        size=7, color=MUTED,
    ))

    doc.build(story)
