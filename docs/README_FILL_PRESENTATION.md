Fill presentation script

How to run (Windows PowerShell):

```powershell
cd e:\PROJECTS\BiasXplorer-Mini
python -m venv .venv
.\.venv\Scripts\activate
pip install python-docx
python scripts\fill_presentation.py
```

Notes:

- The script expects `Project presentation template IT.docx` in the repository root.
- Placeholders in the DOCX should be of the form `{{KEY}}`, where keys match `docs/presentation_fill.json`.
- Output file: `Project presentation - Filled.docx` in repo root.
