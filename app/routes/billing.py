from flask import Blueprint, render_template, jsonify, send_file
from ..models import db, Order
from datetime import datetime
import io

billing_bp = Blueprint('billing', __name__)


@billing_bp.route('/')
def index():
    return render_template('billing.html')


@billing_bp.route('/api/billing/orders')
def get_paid_orders():
    orders = Order.query.filter_by(status='paid').order_by(Order.created_at.desc()).all()
    return jsonify([o.to_dict() for o in orders])


@billing_bp.route('/api/billing/receipt/<int:order_id>')
def generate_receipt(order_id):
    order = Order.query.get_or_404(order_id)
    if order.status != 'paid':
        return jsonify({'error': 'Order not paid'}), 400

    pdf_buffer = _build_pdf(order)
    pdf_buffer.seek(0)
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'receipt_order_{order.id}.pdf'
    )


def _build_pdf(order):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    # Header
    title_style = ParagraphStyle('title', parent=styles['Title'],
                                  fontSize=22, textColor=colors.HexColor('#0f172a'),
                                  alignment=TA_CENTER)
    sub_style = ParagraphStyle('sub', parent=styles['Normal'],
                                fontSize=10, textColor=colors.HexColor('#64748b'),
                                alignment=TA_CENTER)
    story.append(Paragraph("THE RESTAURANT", title_style))
    story.append(Paragraph("Fine Dining & Good Times", sub_style))
    story.append(Spacer(1, 0.5*cm))

    # Order info
    info_style = ParagraphStyle('info', parent=styles['Normal'], fontSize=10)
    story.append(Paragraph(f"<b>Order ID:</b> #{order.id}", info_style))
    story.append(Paragraph(f"<b>Table Number:</b> {order.table_number}", info_style))
    story.append(Paragraph(f"<b>Date:</b> {order.created_at.strftime('%d %B %Y, %H:%M')}", info_style))
    story.append(Spacer(1, 0.5*cm))

    # Items table
    table_data = [['Item', 'Qty', 'Unit Price', 'Subtotal']]
    for item in order.items:
        table_data.append([
            item.menu_item.name if item.menu_item else 'N/A',
            str(item.quantity),
            f'EGP {item.unit_price:.2f}',
            f'EGP {item.quantity * item.unit_price:.2f}',
        ])

    t = Table(table_data, colWidths=[8*cm, 2*cm, 3.5*cm, 3.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.4*cm))

    # Totals
    subtotal = order.total_amount
    vat = round(subtotal * 0.14, 2)
    total = round(subtotal + vat, 2)

    totals_data = [
        ['', 'Subtotal:', f'EGP {subtotal:.2f}'],
        ['', 'VAT (14%):', f'EGP {vat:.2f}'],
        ['', 'TOTAL:', f'EGP {total:.2f}'],
    ]
    totals_table = Table(totals_data, colWidths=[8*cm, 3.5*cm, 5.5*cm])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (1, 2), (-1, 2), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTSIZE', (1, 2), (-1, 2), 12),
        ('LINEABOVE', (1, 2), (-1, 2), 1, colors.HexColor('#0f172a')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 1*cm))

    # Footer
    footer_style = ParagraphStyle('footer', parent=styles['Normal'],
                                   fontSize=9, textColor=colors.HexColor('#94a3b8'),
                                   alignment=TA_CENTER)
    story.append(Paragraph("Thank you for dining with us!", footer_style))
    story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%d/%m/%Y %H:%M UTC')}", footer_style))

    doc.build(story)
    return buffer
