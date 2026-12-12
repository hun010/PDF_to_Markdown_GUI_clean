# PDF to Markdown GUI

A Python desktop application that converts PDFs to Markdown, extracts tables, filters documents by counterparty and date, and generates collated reports.

## Setup

1. Install Python 3 with Tkinter support.
2. Create and activate a virtual environment.
3. Install the dependencies: `pip install -r requirements.txt`.
4. Create a local folder called `Deals_Folder` in the repository directory. Place only PDFs you are permitted to process inside it, optionally grouped by counterparty.
5. Run `python gui_app.py` from the repository directory.

The application creates converted Markdown files in `output_markdown`. Input PDFs, generated outputs, local metadata, and virtual environments are excluded from Git. Never commit confidential documents or credentials.

This is a clean source-only copy; no original input documents, generated deal files, or original commit history are included.
