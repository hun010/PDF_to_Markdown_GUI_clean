import os
import pdfplumber
import camelot
import traceback

# Paths
DEALS_FOLDER = "Deals_Folder"
OUTPUT_FOLDER = "output_markdown"

# Function to convert a single PDF to Markdown
def convert_pdf_to_markdown(pdf_path, markdown_path):
    try:
        print(f"Processing PDF: {pdf_path}")

        # Extract text using pdfplumber
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"

        # Extract tables using camelot
        tables = camelot.read_pdf(pdf_path, pages="all", flavor="stream")

        # Append extracted tables to the text
        for i, table in enumerate(tables):
            text += f"\n--- Table {i+1} ---\n"
            text += table.df.to_markdown(index=False) + "\n"

        # Ensure the output folder exists
        os.makedirs(os.path.dirname(markdown_path), exist_ok=True)

        # Write the combined text and tables to the Markdown file
        with open(markdown_path, "w", encoding="utf-8") as md_file:
            md_file.write(text)

        print(f"Markdown created: {markdown_path}")
        return True
    except Exception as e:
        print(f"Error processing PDF {pdf_path}: {e}")
        traceback.print_exc()
        return False

# Function to process PDFs in the Deals Folder
def process_pdfs():
    for root, _, files in os.walk(DEALS_FOLDER):
        for file in files:
            if file.endswith(".pdf"):
                pdf_path = os.path.join(root, file)
                relative_path = os.path.relpath(root, DEALS_FOLDER)
                markdown_file = os.path.join(OUTPUT_FOLDER, relative_path, file.replace(".pdf", ".md"))

                # Skip processing if the Markdown file is up to date
                if os.path.exists(markdown_file) and os.path.getmtime(markdown_file) >= os.path.getmtime(pdf_path):
                    print(f"Skipping already processed file: {file}")
                    continue

                # Convert the PDF to Markdown
                convert_pdf_to_markdown(pdf_path, markdown_file)
