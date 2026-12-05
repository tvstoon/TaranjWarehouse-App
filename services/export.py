from pathlib import Path
from datetime import datetime
from typing import List
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, A5, landscape
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from database.db import Database


class ExportService:
    """Export data to Excel, PDF, and receipts"""
    
    @staticmethod
    def to_excel(data: List[dict], filename: str, title: str = '') -> str:
        """Export data to Excel file"""
        df = pd.DataFrame(data)
        
        # Remove 'id' column if present
        if 'id' in df.columns:
            df = df.drop('id', axis=1)
        
        output_path = Path.home() / 'Desktop' / f'{filename}.xlsx'
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Report')
            
            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Report']
            
            # Set RTL direction
            worksheet.sheet_view.rightToLeft = True
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return str(output_path)
    
    @staticmethod
    def to_pdf(data: List[dict], filename: str, title: str = '') -> str:
        """Export data to PDF file"""
        output_path = Path.home() / 'Desktop' / f'{filename}.pdf'
        
        # Determine page size based on column count
        cols = list(data[0].keys()) if data else []
        if 'id' in cols:
            cols.remove('id')
        
        page_size = landscape(A4) if len(cols) > 6 else A4
        
        doc = SimpleDocTemplate(str(output_path), pagesize=page_size,
                              rightMargin=30, leftMargin=30,
                              topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=TA_CENTER,
            spaceAfter=20
        )
        
        company_name = Database.get_setting('company_name', 'شرکت فناوری ترنج')
        
        elements.append(Paragraph(company_name, title_style))
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, 12))
        
        # Table data
        if data:
            # Prepare table data
            headers = [str(k) for k in cols]
            table_data = [headers]
            
            for row in data:
                table_data.append([str(row.get(k, '')) for k in cols])
            
            # Create table
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F4C5C')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
        
        doc.build(elements)
        return str(output_path)
    
    @staticmethod
    def create_receipt(tx_ids: List[int]) -> str:
        """Create receipt PDF for OUT transactions"""
        from services.inventory import InventoryService
        
        output_path = Path.home() / 'Desktop' / f'receipt_{tx_ids[0]}.pdf'
        
        # Get transaction data
        transactions = []
        for tx_id in tx_ids:
            txs = InventoryService.get_transactions(tx_id=tx_id)
            if txs:
                transactions.append(txs[0])
        
        if not transactions:
            return ''
        
        first_tx = transactions[0]
        page_size = A5 if len(transactions) <= 6 else A4
        
        doc = SimpleDocTemplate(str(output_path), pagesize=page_size,
                              rightMargin=30, leftMargin=30,
                              topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Company header
        company_name = Database.get_setting('company_name', 'شرکت فناوری ترنج')
        company_phone = Database.get_setting('company_phone', '')
        
        title_style = ParagraphStyle('Title', parent=styles['Heading1'],
                                    fontSize=16, alignment=TA_CENTER, spaceAfter=10)
        normal_style = ParagraphStyle('Normal', parent=styles['Normal'],
                                     fontSize=11, alignment=TA_RIGHT, spaceAfter=6)
        
        elements.append(Paragraph(company_name, title_style))
        if company_phone:
            elements.append(Paragraph(f'تلفن: {company_phone}', normal_style))
        elements.append(Paragraph('رسید خروج کالا', title_style))
        elements.append(Spacer(1, 12))
        
        # Receipt details
        elements.append(Paragraph(f"<b>شماره رسید:</b> {', '.join(map(str, tx_ids))}", normal_style))
        elements.append(Paragraph(f"<b>تاریخ و ساعت خروج:</b> {first_tx['created_at']}", normal_style))
        elements.append(Paragraph(f"<b>گیرنده:</b> {first_tx['person'] or ''}", normal_style))
        elements.append(Paragraph(f"<b>شرکت / سازمان:</b> {first_tx['org'] or ''}", normal_style))
        elements.append(Paragraph(f"<b>شماره تماس:</b> {first_tx['phone'] or ''}", normal_style))
        elements.append(Paragraph(f"<b>شماره فاکتور / حواله:</b> {first_tx['doc_no'] or ''}", normal_style))
        
        if first_tx['notes']:
            elements.append(Paragraph(f"<b>توضیحات:</b> {first_tx['notes']}", normal_style))
        
        elements.append(Spacer(1, 12))
        
        # Items table
        table_data = [['نام کالا', 'بارکد', 'تعداد']]
        total_qty = 0
        
        for tx in transactions:
            table_data.append([
                tx['item_name'],
                tx['barcode'],
                str(tx['qty'])
            ])
            total_qty += tx['qty']
        
        table_data.append(['جمع کل', '', str(total_qty)])
        
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F4C5C')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        doc.build(elements)
        return str(output_path)
