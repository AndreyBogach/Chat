#!/usr/bin/env python3
"""
Generate a Word document (.docx) from the comparative organizational chart
(ПОРІВНЯЛЬНА СХЕМА) of the National Guard of Ukraine regime-secret service.
"""

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml


def add_box(cell, title, positions=None, count=None):
    """Populate a table cell as an org-chart box."""
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0

    for i, line in enumerate(title.split('\n')):
        if i > 0:
            run = p.add_run()
            run.add_break()
        run = p.add_run(line)
        run.bold = True
        run.font.size = Pt(8)
        run.font.name = 'Times New Roman'

    if positions:
        for pos_text in positions:
            p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            for j, line in enumerate(pos_text.split('\n')):
                if j > 0:
                    run = p.add_run()
                    run.add_break()
                run = p.add_run(line)
                run.font.size = Pt(7)
                run.font.name = 'Times New Roman'

    if count is not None:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(str(count))
        run.bold = True
        run.font.size = Pt(10)
        run.font.name = 'Times New Roman'

    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def create_org_chart(doc, section_title, data):
    """Build one org-chart section (table with merged cells)."""
    heading = doc.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.paragraph_format.space_before = Pt(6)
    heading.paragraph_format.space_after = Pt(6)
    run = heading.add_run(section_title)
    run.bold = True
    run.font.size = Pt(12)
    run.font.name = 'Times New Roman'

    branches = data['branches']
    svc_counts = [max(1, len(b.get('services', [{}]))) for b in branches]
    total_rows = sum(svc_counts)

    table = doc.add_table(rows=total_rows, cols=4)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    col_widths = [Cm(4.5), Cm(4.5), Cm(8.5), Cm(8.5)]
    for row in table.rows:
        for i, w in enumerate(col_widths):
            row.cells[i].width = w
        row.height = Cm(2.8)

    cmd_cell = table.cell(0, 0).merge(table.cell(total_rows - 1, 0))
    add_box(cmd_cell, data['commander'])

    main_cell = table.cell(0, 1).merge(table.cell(total_rows - 1, 1))
    add_box(main_cell,
            data['main_unit']['name'],
            data['main_unit'].get('positions'),
            data['main_unit'].get('count'))

    row_offset = 0
    for branch in branches:
        n = max(1, len(branch.get('services', [{}])))

        if n > 1:
            dept_cell = table.cell(row_offset, 2).merge(
                table.cell(row_offset + n - 1, 2))
        else:
            dept_cell = table.cell(row_offset, 2)

        add_box(dept_cell,
                branch['name'],
                branch.get('positions'),
                branch.get('count'))

        for i, svc in enumerate(branch.get('services', [])):
            add_box(table.cell(row_offset + i, 3),
                    svc['name'],
                    svc.get('positions'),
                    svc.get('count'))

        row_offset += n


# ---------------------------------------------------------------------------
# Data extracted from the comparative chart image
# ---------------------------------------------------------------------------

CURRENT_DATA = {
    'commander': 'Командувач\nНаціональної гвардії\nУкраїни',
    'main_unit': {
        'name': 'Режимно-секретна\nслужба',
        'positions': ['(полковник)'],
        'count': 22,
    },
    'branches': [
        {
            'name': 'Відділ безпеки\nсекретної інформації',
            'positions': [
                'Начальник відділу – 1 (полковник)',
                'Старший офіцер – 2 (підполковник)',
            ],
            'count': 3,
            'services': [
                {
                    'name': 'Служба технічного\nзахисту інформації',
                    'positions': [
                        'Старший офіцер – 1 (підполковник)',
                        'Старший офіцер – 2 (підполковник)',
                    ],
                    'count': 3,
                },
            ],
        },
        {
            'name': 'Відділ секретного\nдокументального\nзабезпечення',
            'positions': ['Начальник – 1 (полковник)'],
            'count': 7,
            'services': [
                {
                    'name': 'Служба секретного\nділоводства',
                    'positions': [
                        'Начальник служби – 1 (підполковник)',
                        'Старший офіцер – 1 (підполковник)',
                        'Службовець – 3',
                    ],
                    'count': 5,
                },
                {
                    'name': 'Служба захисного\nзв\'язку',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Старший офіцер – 1 (підполковник)',
                    ],
                    'count': 2,
                },
            ],
        },
        {
            'name': 'Служба шифрувального\nзв\'язку, технічного\nзахисту інформації',
            'positions': ['Начальник служби – 1 (підполковник)'],
            'count': 12,
            'services': [
                {
                    'name': 'Служба шифрувального\nзв\'язку пункту\nвиконання',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Військовослужбовці – 3 (сол. с-нт)',
                    ],
                    'count': 4,
                },
                {
                    'name': 'Служба шифрувального\nобробки секретної\nінформації',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Військовослужбовці – 3 (сол. с-нт)',
                    ],
                    'count': 4,
                },
            ],
        },
    ],
}

PROPOSED_DATA = {
    'commander': 'Командувач\nНаціональної гвардії\nУкраїни',
    'main_unit': {
        'name': 'Режимно-секретна\nслужба',
        'positions': ['(полковник)'],
        'count': 22,
    },
    'branches': [
        {
            'name': 'Відділ безпеки\nсекретної інформації',
            'positions': [
                'Начальник відділу – 1 (полковник)',
                'Начальник відділу – 2 (підполковник)',
            ],
            'count': 3,
            'services': [
                {
                    'name': 'Служба технічного\nзахисту інформації',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Старший офіцер – 2 (підполковник)',
                    ],
                    'count': 3,
                },
            ],
        },
        {
            'name': 'Відділ секретного\nдокументального\nзабезпечення',
            'positions': ['Начальник – 1 (полковник)'],
            'count': 9,
            'services': [
                {
                    'name': 'Служба секретного\nділоводства',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Старший офіцер – 1 (підполковник)',
                        'Службовець – 3',
                    ],
                    'count': 5,
                },
                {
                    'name': 'Підрозділ планування\nта контрольної роботи',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Старший офіцер – 1 (підполковник)',
                    ],
                    'count': 2,
                },
                {
                    'name': 'Служба захисного\nзв\'язку',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Старший офіцер – 1 (підполковник)',
                    ],
                    'count': 2,
                },
            ],
        },
        {
            'name': 'Служба шифрувального\nзв\'язку, технічного\nзахисту інформації',
            'positions': ['Начальник служби – 1 (підполковник)'],
            'count': 12,
            'services': [
                {
                    'name': 'Служба шифрувального\nзв\'язку пункту\nвиконання',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Військовослужбовці – 3 (сол. с-нт)',
                    ],
                    'count': 4,
                },
                {
                    'name': 'Служба обробки\nсекретної інформації',
                    'positions': [
                        'Начальник – 1 (підполковник)',
                        'Військовослужбовці – 3 (сол. с-нт)',
                    ],
                    'count': 4,
                },
            ],
        },
    ],
}


def main():
    doc = Document()

    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21.0)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(1.0)
    section.bottom_margin = Cm(1.0)

    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_para.paragraph_format.space_after = Pt(4)
    run = title_para.add_run('ПОРІВНЯЛЬНА СХЕМА')
    run.bold = True
    run.font.size = Pt(16)
    run.font.name = 'Times New Roman'

    create_org_chart(
        doc,
        'Діючий штат (на воєнний час) реорганізації',
        CURRENT_DATA,
    )

    doc.add_page_break()

    create_org_chart(
        doc,
        'Пропозиції до штату (на воєнний час)',
        PROPOSED_DATA,
    )

    output_path = '/workspace/Порівняльна_схема.docx'
    doc.save(output_path)
    print(f'Document saved to {output_path}')


if __name__ == '__main__':
    main()
