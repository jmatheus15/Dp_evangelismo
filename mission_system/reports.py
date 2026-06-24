# -*- coding: utf-8 -*-
"""
Módulo de Relatórios - Experiência Binária (Sim/Não).
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

class ReportGenerator:
    def __init__(self, teams, leaders, global_score):
        self.teams = teams
        self.leaders = leaders
        self.global_score = global_score

    def get_score_label(self, score):
        return "Excelente"

    def generate_excel(self, filepath):
        wb = openpyxl.Workbook()
        ws1 = wb.active
        ws1.title = "Equipes Oficiais"
        ws1.views.sheetView[0].showGridLines = True
        ws1.append(["Equipe (Cor)", "Líder de Equipe", "Membro Alocado", "Gênero", "Idade", "Já fez Missões?"])
        
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        for i in range(1, 7):
            ws1.cell(row=1, column=i).fill = header_fill
            ws1.cell(row=1, column=i).font = header_font
            ws1.cell(row=1, column=i).alignment = Alignment(horizontal="center")

        row_idx = 2
        for t in self.teams:
            bg_color = "F2F6F9" if t.team_id % 2 == 0 else "FFFFFF"
            for p in t.participants:
                ws1.append([t.color_name, t.leader_name, p.name, p.gender, p.age, p.experience_str])
                for i in range(1, 7):
                    c = ws1.cell(row=row_idx, column=i)
                    c.fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
                    c.alignment = Alignment(horizontal="center" if i not in [2,3] else "left")
                row_idx += 1

        ws2 = wb.create_sheet(title="Estatísticas do Projeto")
        ws2.views.sheetView[0].showGridLines = True
        ws2.append(["Equipe", "Total Membros", "Homens", "Mulheres", "Menores", "Com Experiência", "Sem Experiência", "Idade Média"])
        for i in range(1, 9):
            ws2.cell(row=1, column=i).fill = header_fill
            ws2.cell(row=1, column=i).font = header_font

        for t in self.teams:
            m = t.get_metrics()
            ws2.append([m["Cor"], m["Total"], m["Homens"], m["Mulheres"], m["Menores"], m["Alta"], m["Nenhuma"], round(m["Idade_Media"], 1)])
        wb.save(filepath)

    def generate_pdf(self, filepath):
        doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        styles = getSampleStyleSheet()
        
        title_s = ParagraphStyle('T', fontName='Helvetica-Bold', fontSize=20, textColor=colors.HexColor('#1F4E78'), alignment=1, spaceAfter=20)
        team_s = ParagraphStyle('Tm', fontName='Helvetica-Bold', fontSize=14, textColor=colors.HexColor('#2E75B6'), spaceBefore=10, spaceAfter=2)
        lead_s = ParagraphStyle('Ld', fontName='Helvetica-Oblique', fontSize=11, textColor=colors.HexColor('#555555'), spaceAfter=10)
        th = ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=10, textColor=colors.white, alignment=1)
        td = ParagraphStyle('TD', fontName='Helvetica', fontSize=9, alignment=1)

        elements = []
        elements.append(Paragraph("Divisão de Equipes Missionárias", title_s))
        
        for t in self.teams:
            elements.append(Paragraph(f"EQUIPE {t.color_name}", team_s))
            elements.append(Paragraph(f"<b>Líder Oficial:</b> {t.leader_name}", lead_s))
            
            t_data = [[Paragraph("Membro da Equipe", th), Paragraph("Gênero", th), Paragraph("Idade", th), Paragraph("Já Fez Missões?", th)]]
            for p in t.participants:
                t_data.append([Paragraph(p.name, ParagraphStyle('L', parent=td, alignment=0)), Paragraph(p.gender, td), Paragraph(f"{p.age} anos", td), Paragraph(p.experience_str, td)])
            
            table = Table(t_data, colWidths=[220, 80, 80, 120])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E78')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D9D9D9')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
            ]))
            elements.append(table)
            elements.append(PageBreak())
        doc.build(elements)