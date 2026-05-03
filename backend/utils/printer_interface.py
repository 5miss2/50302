from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import platform
import subprocess

class PrinterInterface(ABC):
    @abstractmethod
    def print_receipt(self, data: Dict[str, Any]) -> bool:
        pass
    
    @abstractmethod
    def print_document(self, file_path: str) -> bool:
        pass

class PDFReceiptGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_fonts()
    
    def _setup_fonts(self):
        try:
            if platform.system() == 'Windows':
                font_paths = [
                    'C:/Windows/Fonts/simhei.ttf',
                    'C:/Windows/Fonts/msyh.ttc',
                    'C:/Windows/Fonts/simsun.ttc'
                ]
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                        break
        except Exception as e:
            print(f"字体加载警告: {e}")
    
    def generate_transaction_receipt(self, data: Dict[str, Any], output_path: str) -> bool:
        try:
            doc = SimpleDocTemplate(
                output_path,
                pagesize=landscape(A4),
                rightMargin=20*mm,
                leftMargin=20*mm,
                topMargin=20*mm,
                bottomMargin=20*mm
            )
            
            elements = []
            
            title_style = ParagraphStyle(
                'Title',
                parent=self.styles['Title'],
                fontSize=24,
                spaceAfter=20,
                alignment=1,
                fontName='ChineseFont' if 'ChineseFont' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
            )
            
            normal_style = ParagraphStyle(
                'Normal',
                parent=self.styles['Normal'],
                fontSize=12,
                spaceAfter=6,
                fontName='ChineseFont' if 'ChineseFont' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
            )
            
            elements.append(Paragraph('废品回收站 - 收购单', title_style))
            elements.append(Spacer(1, 10*mm))
            
            header_data = [
                ['交易单号:', data.get('transaction_no', ''), '打印时间:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                ['车牌号:', data.get('plate_number', ''), '司机:', data.get('driver_name', '')],
                ['货名:', data.get('category_name', ''), '单位:', data.get('unit', 'kg')],
            ]
            
            header_table = Table(header_data, colWidths=[60*mm, 80*mm, 60*mm, 80*mm])
            header_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if 'ChineseFont' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(header_table)
            elements.append(Spacer(1, 10*mm))
            
            weight_data = [
                ['项目', '重量(kg)', '杂质率(%)', '扣重(kg)', '结算重量(kg)'],
                [
                    '毛重', f"{data.get('gross_weight', 0):.2f}", '-', '-', '-',
                ],
                [
                    '皮重', f"{data.get('tare_weight', 0):.2f}", '-', '-', '-',
                ],
                [
                    '净重', f"{data.get('net_weight', 0):.2f}", 
                    f"{data.get('impurity_rate', 0):.2f}",
                    f"{data.get('impurity_weight', 0):.2f}",
                    f"{data.get('actual_weight', 0):.2f}",
                ]
            ]
            
            weight_table = Table(weight_data, colWidths=[60*mm, 60*mm, 60*mm, 60*mm, 80*mm])
            weight_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if 'ChineseFont' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(weight_table)
            elements.append(Spacer(1, 10*mm))
            
            price_data = [
                ['单价(元/kg)', f"{data.get('unit_price', 0):.2f}"],
                ['基础金额(元)', f"{data.get('base_amount', 0):.2f}"],
                ['杂质扣减(元)', f"{data.get('impurity_deduction', 0):.2f}"],
                ['其他扣减(元)', f"{data.get('other_deduction', 0):.2f}"],
                ['税额(元)', f"{data.get('tax_amount', 0):.2f}"],
                ['应付金额(元)', f"{data.get('total_amount', 0):.2f}"],
                ['实付金额(元)', f"{data.get('actual_amount', 0):.2f}"],
            ]
            
            price_table = Table(price_data, colWidths=[80*mm, 120*mm])
            price_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if 'ChineseFont' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 14),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.lightgreen),
                ('FONTSIZE', (-1, -1), (-1, -1), 18),
                ('FONTWEIGHT', (-1, -1), (-1, -1), 'BOLD'),
            ]))
            elements.append(price_table)
            elements.append(Spacer(1, 15*mm))
            
            signature_data = [
                ['过磅员:', '', '司磅员:', '', '司机签字:', ''],
            ]
            
            signature_table = Table(signature_data, colWidths=[50*mm, 60*mm, 50*mm, 60*mm, 50*mm, 60*mm])
            signature_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if 'ChineseFont' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
                ('LINEABOVE', (1, 0), (1, 0), 1, colors.black),
                ('LINEABOVE', (3, 0), (3, 0), 1, colors.black),
                ('LINEABOVE', (5, 0), (5, 0), 1, colors.black),
            ]))
            elements.append(signature_table)
            
            doc.build(elements)
            return True
        except Exception as e:
            print(f"生成PDF失败: {e}")
            return False

class WindowsPrinter(PrinterInterface):
    def __init__(self, printer_name: str = None):
        self.printer_name = printer_name
        self.pdf_generator = PDFReceiptGenerator()
    
    def print_receipt(self, data: Dict[str, Any]) -> bool:
        temp_dir = os.path.join(os.getcwd(), 'temp')
        os.makedirs(temp_dir, exist_ok=True)
        
        file_path = os.path.join(temp_dir, f"receipt_{data.get('transaction_no', 'unknown')}.pdf")
        
        if not self.pdf_generator.generate_transaction_receipt(data, file_path):
            return False
        
        return self.print_document(file_path)
    
    def print_document(self, file_path: str) -> bool:
        try:
            if platform.system() == 'Windows':
                if self.printer_name:
                    command = f'start /min Print /D:"{self.printer_name}" "{file_path}"'
                else:
                    command = f'start /min Print "{file_path}"'
                
                subprocess.Popen(command, shell=True)
                return True
            else:
                print(f"非Windows系统暂不支持自动打印: {file_path}")
                return False
        except Exception as e:
            print(f"打印失败: {e}")
            return False

class MockPrinter(PrinterInterface):
    def __init__(self):
        self.pdf_generator = PDFReceiptGenerator()
    
    def print_receipt(self, data: Dict[str, Any]) -> bool:
        temp_dir = os.path.join(os.getcwd(), 'temp')
        os.makedirs(temp_dir, exist_ok=True)
        
        file_path = os.path.join(temp_dir, f"receipt_{data.get('transaction_no', 'unknown')}.pdf")
        
        result = self.pdf_generator.generate_transaction_receipt(data, file_path)
        if result:
            print(f"[模拟打印] 收据已保存到: {file_path}")
        return result
    
    def print_document(self, file_path: str) -> bool:
        print(f"[模拟打印] 打印文档: {file_path}")
        return True

_printer_instance: Optional[PrinterInterface] = None

def get_printer() -> Optional[PrinterInterface]:
    global _printer_instance
    return _printer_instance

def init_printer(config: dict = None):
    global _printer_instance
    
    if config is None:
        config = {}
    
    if config.get('mock', True):
        _printer_instance = MockPrinter()
    else:
        printer_name = config.get('printer_name')
        _printer_instance = WindowsPrinter(printer_name)
    
    return True
