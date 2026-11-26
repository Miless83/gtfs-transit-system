"""
Pure-Python PDF Generator (Zero-Dependency)
Generates high-quality multi-page PDF documents without external libraries.
"""

import sys
import os

class SimplePDF:
    def __init__(self, filename, title="Mini-Project Review Report"):
        self.filename = filename
        self.title = title
        self.pages = []
        self.current_stream = []
        self.width = 595.28  # A4 width in points
        self.height = 841.89 # A4 height in points
        self.margin_left = 45.0
        self.margin_right = 45.0
        self.margin_top = 50.0
        self.margin_bottom = 50.0
        self.y = self.height - self.margin_top
        self.page_number = 1

    def _start_new_page(self):
        if self.current_stream:
            self._add_page_footer()
            self.pages.append("".join(self.current_stream))
            self.current_stream = []
            self.page_number += 1
        self.y = self.height - self.margin_top
        self._add_page_header()

    def _add_page_header(self):
        # Header banner line
        self.current_stream.append(f"q 0.15 0.25 0.45 rg 0.15 0.25 0.45 RG 1 w {self.margin_left} {self.height - 35} m {self.width - self.margin_right} {self.height - 35} l S Q\n")
        self.current_stream.append(f"BT /F1 8 Tf 0.4 0.4 0.4 rg {self.margin_left} {self.height - 30} Td (GTFS TRANSIT INTELLIGENCE SYSTEM - MINI-PROJECT REVIEW) Tj ET\n")
        self.current_stream.append(f"BT /F1 8 Tf 0.4 0.4 0.4 rg {self.width - self.margin_right - 60} {self.height - 30} Td (VTU / 2026) Tj ET\n")

    def _add_page_footer(self):
        # Footer line
        self.current_stream.append(f"q 0.8 0.8 0.8 RG 0.5 w {self.margin_left} 40 m {self.width - self.margin_right} 40 l S Q\n")
        page_str = f"Page {self.page_number}"
        self.current_stream.append(f"BT /F1 8 Tf 0.5 0.5 0.5 rg {self.width / 2 - 15} 28 Td ({page_str}) Tj ET\n")
        self.current_stream.append(f"BT /F1 8 Tf 0.5 0.5 0.5 rg {self.margin_left} 28 Td (Confidential - Academic Review Document) Tj ET\n")

    def check_space(self, needed_pt):
        if self.y - needed_pt < self.margin_bottom:
            self._start_new_page()

    def add_title(self, text, subtitle=None):
        if not self.pages and not self.current_stream:
            self._start_new_page()
        self.check_space(70)
        # Title background box
        box_h = 55 if subtitle else 40
        self.current_stream.append(f"q 0.08 0.25 0.55 rg {self.margin_left} {self.y - box_h + 10} {self.width - self.margin_left - self.margin_right} {box_h} re f Q\n")
        self.current_stream.append(f"BT /F2 16 Tf 1 1 1 rg {self.margin_left + 15} {self.y - 12} Td ({self._escape(text)}) Tj ET\n")
        if subtitle:
            self.current_stream.append(f"BT /F1 10 Tf 0.85 0.92 1 rg {self.margin_left + 15} {self.y - 30} Td ({self._escape(subtitle)}) Tj ET\n")
        self.y -= (box_h + 15)

    def add_section(self, rubric_title, marks):
        self.check_space(45)
        self.y -= 10
        # Banner bar
        self.current_stream.append(f"q 0.93 0.95 0.98 rg {self.margin_left} {self.y - 20} {self.width - self.margin_left - self.margin_right} 22 re f Q\n")
        self.current_stream.append(f"q 0.15 0.35 0.75 rg {self.margin_left} {self.y - 20} 5 22 re f Q\n")
        self.current_stream.append(f"BT /F2 12 Tf 0.1 0.2 0.45 rg {self.margin_left + 14} {self.y - 14} Td ({self._escape(rubric_title.upper())} - [{marks}]) Tj ET\n")
        self.y -= 30

    def add_question(self, q_num, question_text):
        self.check_space(40)
        self.y -= 6
        self.current_stream.append(f"BT /F2 10.5 Tf 0.12 0.24 0.48 rg {self.margin_left} {self.y} Td (Q{q_num}. {self._escape(question_text)}) Tj ET\n")
        self.y -= 16

    def add_paragraph(self, text, indent=0, bold=False, color=(0.15, 0.15, 0.15)):
        font = "/F2" if bold else "/F1"
        size = 9.5
        line_height = 13.5
        max_w = (self.width - self.margin_left - self.margin_right) - indent
        
        words = text.split(" ")
        lines = []
        cur_line = []
        cur_len = 0
        
        # Approximate character width: 5.0 pt for regular, 5.5 pt for bold
        char_w = 5.2 if bold else 4.7
        
        for w in words:
            w_len = len(w) * char_w
            if cur_len + w_len + char_w <= max_w:
                cur_line.append(w)
                cur_len += w_len + char_w
            else:
                lines.append(" ".join(cur_line))
                cur_line = [w]
                cur_len = w_len
        if cur_line:
            lines.append(" ".join(cur_line))
            
        for line in lines:
            self.check_space(line_height)
            self.current_stream.append(f"BT {font} {size} Tf {color[0]} {color[1]} {color[2]} rg {self.margin_left + indent} {self.y} Td ({self._escape(line)}) Tj ET\n")
            self.y -= line_height
        self.y -= 4

    def add_bullet(self, bold_prefix, text):
        line_height = 13.5
        full_text = f"{bold_prefix} {text}"
        self.check_space(line_height + 4)
        # Bullet circle
        self.current_stream.append(f"q 0.2 0.4 0.8 rg {self.margin_left + 12} {self.y + 3} 3 3 re f Q\n")
        self.add_paragraph(full_text, indent=22)

    def add_callout(self, text, title="KEY TAKEAWAY (Simple Kid Explanation)"):
        self.check_space(50)
        box_w = self.width - self.margin_left - self.margin_right
        # Estimate height
        lines = len(text) // 75 + 2
        box_h = lines * 13 + 24
        self.current_stream.append(f"q 0.98 0.98 0.95 rg 0.85 0.75 0.35 RG 1 w {self.margin_left} {self.y - box_h + 10} {box_w} {box_h} re b Q\n")
        self.current_stream.append(f"BT /F2 9.5 Tf 0.6 0.4 0.05 rg {self.margin_left + 12} {self.y - 4} Td ([!] {self._escape(title)}:) Tj ET\n")
        
        saved_y = self.y - 18
        self.y = saved_y
        self.add_paragraph(text, indent=12, color=(0.25, 0.2, 0.1))
        self.y -= 6

    def add_table(self, headers, rows, col_widths):
        table_w = sum(col_widths)
        row_h = 18
        header_h = 20
        total_h = header_h + len(rows) * row_h + 10
        self.check_space(total_h)
        
        # Header background
        self.current_stream.append(f"q 0.18 0.28 0.48 rg {self.margin_left} {self.y - header_h + 4} {table_w} {header_h} re f Q\n")
        
        # Header text
        cur_x = self.margin_left
        for i, h in enumerate(headers):
            self.current_stream.append(f"BT /F2 8.5 Tf 1 1 1 rg {cur_x + 6} {self.y - 10} Td ({self._escape(h)}) Tj ET\n")
            cur_x += col_widths[i]
        self.y -= header_h
        
        # Rows
        for r_idx, row in enumerate(rows):
            bg = "0.96 0.97 0.99" if r_idx % 2 == 1 else "1 1 1"
            self.current_stream.append(f"q {bg} rg {self.margin_left} {self.y - row_h + 4} {table_w} {row_h} re f Q\n")
            # Border
            self.current_stream.append(f"q 0.85 0.88 0.92 RG 0.5 w {self.margin_left} {self.y - row_h + 4} {table_w} {row_h} re s Q\n")
            
            cur_x = self.margin_left
            for i, cell in enumerate(row):
                self.current_stream.append(f"BT /F1 8 Tf 0.15 0.15 0.15 rg {cur_x + 6} {self.y - 9} Td ({self._escape(str(cell))}) Tj ET\n")
                cur_x += col_widths[i]
            self.y -= row_h
        self.y -= 8

    def _escape(self, text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def save(self):
        if self.current_stream:
            self._add_page_footer()
            self.pages.append("".join(self.current_stream))
            
        objects = []
        # Obj 1: Catalog
        objects.append("<< /Type /Catalog /Pages 2 0 R >>")
        
        # Obj 2: Pages (Kids placeholder)
        kids_refs = []
        page_obj_start = 5
        for i in range(len(self.pages)):
            kids_refs.append(f"{page_obj_start + i * 2} 0 R")
        pages_dict = f"<< /Type /Pages /Kids [{' '.join(kids_refs)}] /Count {len(self.pages)} >>"
        objects.append(pages_dict)
        
        # Obj 3: Font Helvetica
        objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        # Obj 4: Font Helvetica-Bold
        objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
        
        # Page and Content objects
        for i, page_stream in enumerate(self.pages):
            page_obj_id = page_obj_start + i * 2
            content_obj_id = page_obj_id + 1
            
            page_obj = (
                f"<< /Type /Page /Parent 2 0 R "
                f"/MediaBox [0 0 {self.width} {self.height}] "
                f"/Contents {content_obj_id} 0 R "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>"
            )
            objects.append(page_obj)
            
            stream_bytes = page_stream.encode('latin1')
            content_obj = f"<< /Length {len(stream_bytes)} >>\nstream\n{page_stream}\nendstream"
            objects.append(content_obj)
            
        # Build PDF with xref
        pdf = bytearray()
        pdf.extend(b"%PDF-1.4\n")
        pdf.extend(b"%\xe2\xe3\xcf\xd3\n")
        
        xref_offsets = []
        for i, obj_content in enumerate(objects):
            xref_offsets.append(len(pdf))
            obj_num = i + 1
            pdf.extend(f"{obj_num} 0 obj\n{obj_content}\nendobj\n".encode('latin1'))
            
        xref_start = len(pdf)
        pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode('latin1'))
        pdf.extend(b"0000000000 65535 f \n")
        for offset in xref_offsets:
            pdf.extend(f"{offset:010d} 00000 n \n".encode('latin1'))
            
        trailer = (
            f"trailer\n"
            f"<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_start}\n%%EOF\n"
        )
        pdf.extend(trailer.encode('latin1'))
        
        with open(self.filename, "wb") as f:
            f.write(pdf)
        print(f"PDF successfully generated: {self.filename} ({len(pdf)} bytes, {len(self.pages)} pages)")
