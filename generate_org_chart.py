from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import copy


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'</w:tcBorders>'
    )
    for edge, val in kwargs.items():
        element = parse_xml(
            f'<w:{edge} {nsdecls("w")} w:val="{val.get("val", "single")}" '
            f'w:sz="{val.get("sz", "4")}" w:space="0" '
            f'w:color="{val.get("color", "000000")}"/>'
        )
        tcBorders.append(element)
    tcPr.append(tcBorders)


def set_cell_shading(cell, color):
    shading = parse_xml(
        f'<w:shd {nsdecls("w")} w:fill="{color}" w:val="clear"/>'
    )
    cell._tc.get_or_add_tcPr().append(shading)


def remove_cell_borders(cell):
    set_cell_border(cell,
        top={"val": "none", "sz": "0"},
        bottom={"val": "none", "sz": "0"},
        start={"val": "none", "sz": "0"},
        end={"val": "none", "sz": "0"},
    )


def set_box_borders(cell):
    set_cell_border(cell,
        top={"val": "single", "sz": "8", "color": "000000"},
        bottom={"val": "single", "sz": "8", "color": "000000"},
        start={"val": "single", "sz": "8", "color": "000000"},
        end={"val": "single", "sz": "8", "color": "000000"},
    )


def add_text_to_cell(cell, text, bold=False, size=8, alignment=WD_ALIGN_PARAGRAPH.CENTER):
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]
    p.alignment = alignment
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = 'Times New Roman'
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def add_multiline_to_cell(cell, lines, bold_first=False, size=7, alignment=WD_ALIGN_PARAGRAPH.CENTER):
    cell.paragraphs[0].clear()
    for i, line in enumerate(lines):
        if i == 0:
            p = cell.paragraphs[0]
        else:
            p = cell.add_paragraph()
        p.alignment = alignment
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(9)
        run = p.add_run(line)
        run.bold = bold_first and i == 0
        run.font.size = Pt(size)
        run.font.name = 'Times New Roman'
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def add_number_to_cell(cell, number, size=9):
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(str(number))
    run.bold = True
    run.font.size = Pt(size)
    run.font.name = 'Times New Roman'
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def clear_cell(cell):
    cell.paragraphs[0].clear()
    remove_cell_borders(cell)


def set_column_widths(table, widths):
    for row in table.rows:
        for i, width in enumerate(widths):
            if i < len(row.cells):
                row.cells[i].width = width


def create_org_section(doc, section_title, is_current=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(section_title)
    run.bold = True
    run.font.size = Pt(11)
    run.font.name = 'Times New Roman'

    # --- ROW 1: Commander + Referent ---
    table1 = doc.add_table(rows=1, cols=5)
    table1.alignment = WD_TABLE_ALIGNMENT.CENTER

    for cell in table1.rows[0].cells:
        clear_cell(cell)

    cmd_cell = table1.cell(0, 1)
    cmd_cell.merge(table1.cell(0, 2))
    add_text_to_cell(cmd_cell, "Командувач Національної гвардії України", bold=True, size=9)
    set_box_borders(cmd_cell)

    ref_cell = table1.cell(0, 3)
    add_text_to_cell(ref_cell, "Референт\n(полковник)", bold=False, size=8)
    set_box_borders(ref_cell)

    clear_cell(table1.cell(0, 0))
    clear_cell(table1.cell(0, 4))

    # --- Connector line ---
    p_conn = doc.add_paragraph()
    p_conn.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_conn.paragraph_format.space_before = Pt(0)
    p_conn.paragraph_format.space_after = Pt(0)
    run = p_conn.add_run("│")
    run.font.size = Pt(8)

    # --- ROW 2: Розвідувально-секретна служба ---
    if is_current:
        rss_data = [
            "Розвідувально-секретна служба",
            "Начальник — 1 (полковник);",
            "старший офіцер — 1;",
            "старший офіцер — 2 (підполковник);"
        ]
        rss_total = 22
    else:
        rss_data = [
            "Розвідувально-секретна служба",
            "Начальник — 1 (полковник);",
            "старший офіцер — 1;",
            "старший офіцер — 2 (підполковник);"
        ]
        rss_total = 22

    table2 = doc.add_table(rows=2, cols=3)
    table2.alignment = WD_TABLE_ALIGNMENT.CENTER

    for r in table2.rows:
        for c in r.cells:
            clear_cell(c)

    rss_cell = table2.cell(0, 0)
    rss_cell.merge(table2.cell(0, 2))
    add_multiline_to_cell(rss_cell, rss_data, bold_first=True, size=8)
    set_box_borders(rss_cell)

    num_cell = table2.cell(1, 1)
    add_number_to_cell(num_cell, rss_total)
    clear_cell(table2.cell(1, 0))
    clear_cell(table2.cell(1, 2))

    # --- Connector ---
    p_conn2 = doc.add_paragraph()
    p_conn2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_conn2.paragraph_format.space_before = Pt(0)
    p_conn2.paragraph_format.space_after = Pt(0)
    run2 = p_conn2.add_run("┌──────────────────────┼──────────────────────┐")
    run2.font.size = Pt(7)
    run2.font.name = 'Courier New'

    # --- ROW 3: Three departments ---
    if is_current:
        dept1_lines = [
            "Відділ безпеки секретної",
            "інформації",
            "Начальник — 1 (підполковник);",
            "Заступник — 1 (підполковник);",
            "старший офіцер — 1 (підполковник);"
        ]
        dept1_num = 3

        dept2_lines = [
            "Служба технічного захисту",
            "інформації",
            "старший офіцер — 1 (підполковник);",
            "старший офіцер — 2 (підполковник);"
        ]
        dept2_num = 3

        dept3_lines = [
            "Відділ секретного",
            "документального забезпечення",
            "Начальник — 1 (полковник);"
        ]
        dept3_num = 7
    else:
        dept1_lines = [
            "Відділ безпеки секретної",
            "інформації",
            "Начальник — 1 (підполковник);",
            "старший офіцер — 1 (підполковник);",
            "старший офіцер — 2 (підполковник);"
        ]
        dept1_num = 3

        dept2_lines = [
            "Відділ шифрування та",
            "експертної роботи",
            "Заступник управління —",
            "1 (полковник);"
        ]
        dept2_num = 9

        dept3_lines = [
            "Відділ секретного",
            "документального забезпечення",
            "Начальник — 1 (полковник);"
        ]
        dept3_num = 12

    table3 = doc.add_table(rows=2, cols=7)
    table3.alignment = WD_TABLE_ALIGNMENT.CENTER

    for r in table3.rows:
        for c in r.cells:
            clear_cell(c)

    d1_cell = table3.cell(0, 0)
    d1_cell.merge(table3.cell(0, 1))
    add_multiline_to_cell(d1_cell, dept1_lines, bold_first=True, size=7)
    set_box_borders(d1_cell)

    d2_cell = table3.cell(0, 3)
    add_multiline_to_cell(d2_cell, dept2_lines, bold_first=True, size=7)
    set_box_borders(d2_cell)

    d3_cell = table3.cell(0, 5)
    d3_cell.merge(table3.cell(0, 6))
    add_multiline_to_cell(d3_cell, dept3_lines, bold_first=True, size=7)
    set_box_borders(d3_cell)

    clear_cell(table3.cell(0, 2))
    clear_cell(table3.cell(0, 4))

    n1_cell = table3.cell(1, 0)
    n1_cell.merge(table3.cell(1, 1))
    add_number_to_cell(n1_cell, dept1_num)

    add_number_to_cell(table3.cell(1, 3), dept2_num)

    n3_cell = table3.cell(1, 5)
    n3_cell.merge(table3.cell(1, 6))
    add_number_to_cell(n3_cell, dept3_num)

    clear_cell(table3.cell(1, 2))
    clear_cell(table3.cell(1, 4))

    # --- Connector ---
    p_conn3 = doc.add_paragraph()
    p_conn3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_conn3.paragraph_format.space_before = Pt(0)
    p_conn3.paragraph_format.space_after = Pt(0)
    run3 = p_conn3.add_run("┌──────────┬──────────┼──────────┬──────────┐")
    run3.font.size = Pt(6)
    run3.font.name = 'Courier New'

    # --- ROW 4: Sub-departments ---
    if is_current:
        sub_depts = [
            {
                "lines": [
                    "Служба шифрувального",
                    "зв'язку та технічних засобів",
                    "Начальник — 1;",
                    "Військовослужбовці — ",
                    "старший офіцер — 1 (підполковник);"
                ],
                "num": 12,
            },
            {
                "lines": [
                    "Служба електронного",
                    "обліку, спец. інформ.",
                    "Начальник — 1 (підполковник);",
                    "підполковник — 1;"
                ],
                "num": 2,
            },
            {
                "lines": [
                    "Служба діловодної роботи",
                    "Начальник — 1 (підполковник);",
                    "діловод категорії — 1;"
                ],
                "num": 5,
            },
            {
                "lines": [
                    "Начальник відділу",
                    "старший офіцер — 1",
                    "(підполковник);"
                ],
                "num": 2,
            },
            {
                "lines": [
                    "Служба секретного діловодства",
                    "Начальник — 1 (підполковник);",
                    "діловод 3 категорії — 3 (сол. с-мт);",
                    "Військовослужб. виконання — "
                ],
                "num": 4,
            },
        ]
    else:
        sub_depts = [
            {
                "lines": [
                    "Служба секретного діловодства",
                    "(Штабс-сержантський)",
                    "Начальник — 1 (підполковник);",
                    "діловод 3 категорії — 3;"
                ],
                "num": 12,
            },
            {
                "lines": [
                    "Служба діловодної роботи",
                    "Начальник — 1 (підполковник);",
                    "діловод категорії — 1;"
                ],
                "num": 2,
            },
            {
                "lines": [
                    "Начальник — 1 (підполковник);",
                    "діловод категорії — 1;",
                    "підполковник — 1;"
                ],
                "num": 5,
            },
            {
                "lines": [
                    "Служба адміністрування",
                    "інформаційних ресурсів",
                    "старший офіцер — 1 (підполковник);",
                    "старший офіцер — 2 (підполковник);"
                ],
                "num": 2,
            },
            {
                "lines": [
                    "Служба технічного захисту",
                    "інформації",
                    "старший офіцер — 1 (підполковник);",
                    "підполковник — 1;",
                    "(підполковник);"
                ],
                "num": 4,
            },
        ]

    num_subs = len(sub_depts)
    num_cols = num_subs * 2 - 1
    table4 = doc.add_table(rows=2, cols=num_cols)
    table4.alignment = WD_TABLE_ALIGNMENT.CENTER

    for r in table4.rows:
        for c in r.cells:
            clear_cell(c)

    for i, sub in enumerate(sub_depts):
        col_idx = i * 2
        sub_cell = table4.cell(0, col_idx)
        add_multiline_to_cell(sub_cell, sub["lines"], bold_first=True, size=6)
        set_box_borders(sub_cell)

        num_cell = table4.cell(1, col_idx)
        add_number_to_cell(num_cell, sub["num"], size=8)

        if col_idx + 1 < num_cols:
            clear_cell(table4.cell(0, col_idx + 1))
            clear_cell(table4.cell(1, col_idx + 1))

    doc.add_paragraph()


def main():
    doc = Document()

    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21.0)
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(6)
    title.paragraph_format.space_after = Pt(12)
    run = title.add_run("ПОРІВНЯЛЬНА СХЕМА")
    run.bold = True
    run.font.size = Pt(14)
    run.font.name = 'Times New Roman'

    create_org_section(
        doc,
        "Діючий штат (на воєнний час) реорганізації",
        is_current=True
    )

    doc.add_page_break()

    create_org_section(
        doc,
        "Пропозиції до штату (на воєнний час)",
        is_current=False
    )

    doc.save("/workspace/Порівняльна_схема.docx")
    print("Word document saved: /workspace/Порівняльна_схема.docx")


if __name__ == "__main__":
    main()
