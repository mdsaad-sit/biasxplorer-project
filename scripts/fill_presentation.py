import json
from docx import Document
import sys
import os

TEMPLATE = os.path.join(os.path.dirname(__file__), '..',
                        'Project presentation template IT.docx')
OUT = os.path.join(os.path.dirname(__file__), '..',
                   'Project presentation - Filled.docx')


def load_replacements(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def replace_placeholders(doc, replacements):
    # Replace in paragraphs
    for p in doc.paragraphs:
        for key, val in replacements.items():
            placeholder = f'{{{{{key}}}}}'
            if placeholder in p.text:
                p.text = p.text.replace(placeholder, val)
    # Replace in tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for key, val in replacements.items():
                    placeholder = f'{{{{{key}}}}}'
                    if placeholder in cell.text:
                        cell.text = cell.text.replace(placeholder, val)


if __name__ == '__main__':
    try:
        rep_path = os.path.join(os.path.dirname(
            __file__), '..', 'docs', 'presentation_fill.json')
        reps = load_replacements(rep_path)
        doc = Document(TEMPLATE)
        replace_placeholders(doc, reps)
        doc.save(OUT)
        print('Filled presentation saved to:', OUT)
    except Exception as e:
        print('Error:', e)
        sys.exit(1)
