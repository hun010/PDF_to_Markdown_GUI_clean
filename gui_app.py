import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import json
from markdown_converter import process_pdfs
import re
from datetime import datetime
import subprocess
from tkcalendar import DateEntry  # Import DateEntry for date picker

# Fixed folder paths
DEALS_FOLDER = "Deals_Folder"
OUTPUT_FOLDER = "output_markdown"
METADATA_FILE = "metadata.json"

class PDFProcessingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF-to-Markdown Processing App")
        self.root.geometry("800x600")

        # Display the Deals Folder
        tk.Label(root, text="Deals Folder:").pack(pady=5)
        tk.Label(root, text=f"{os.path.abspath(DEALS_FOLDER)}", fg="blue").pack(pady=5)

        # Button to open the folder in the file explorer
        tk.Button(root, text="Open Deals Folder", command=self.open_folder).pack(pady=5)

        # PDF Processing Button
        tk.Button(root, text="Convert PDFs to Markdown", command=self.convert_pdfs).pack(pady=10)

        # Filtering Options
        tk.Label(root, text="Filter and Generate Report:").pack(pady=5)

        # Counterparty Dropdown
        tk.Label(root, text="Select Counterparty:").pack(pady=5)
        self.counterparty_var = tk.StringVar()
        self.counterparty_dropdown = ttk.Combobox(root, textvariable=self.counterparty_var, state="readonly")
        self.counterparty_dropdown.pack(pady=5)

        # Start Date Picker
        tk.Label(root, text="Start Date:").pack(pady=5)
        self.start_date_picker = DateEntry(root, width=30, background="darkblue", foreground="white", date_pattern="yyyy-mm-dd")
        self.start_date_picker.pack(pady=5)

        # End Date Picker
        tk.Label(root, text="End Date:").pack(pady=5)
        self.end_date_picker = DateEntry(root, width=30, background="darkblue", foreground="white", date_pattern="yyyy-mm-dd")
        self.end_date_picker.pack(pady=5)

        tk.Button(root, text="Generate Report", command=self.generate_report).pack(pady=10)

        # Reset Data Button
        tk.Button(root, text="Reset Data", command=self.reset_data).pack(pady=10)

        # Logs Display
        tk.Label(root, text="Logs:").pack(pady=5)
        self.logs_text = tk.Text(root, height=15, width=100)
        self.logs_text.pack(pady=5)

        # Populate counterparty dropdown
        self.update_counterparty_dropdown()

    def open_folder(self):
        """Open the Deals Folder in the file explorer."""
        folder_path = os.path.abspath(DEALS_FOLDER)
        if os.path.exists(folder_path):
            if os.name == "nt":  # Windows
                subprocess.run(["explorer", folder_path])
            elif os.name == "posix":  # macOS/Linux
                subprocess.run(["open", folder_path])
            else:
                messagebox.showerror("Error", "Unsupported operating system.")
        else:
            messagebox.showerror("Error", "Deals Folder does not exist.")

    def convert_pdfs(self):
        """Convert PDFs to Markdown."""
        process_pdfs()  # Call your conversion logic
        self.logs_text.insert(tk.END, "PDF-to-Markdown conversion completed.\n")
        messagebox.showinfo("Success", "PDFs converted to Markdown.")
        self.update_counterparty_dropdown()

    def update_counterparty_dropdown(self):
        """Update the counterparty dropdown with available folders."""
        if os.path.exists(OUTPUT_FOLDER):
            options = [name for name in os.listdir(OUTPUT_FOLDER) if os.path.isdir(os.path.join(OUTPUT_FOLDER, name))]
            self.counterparty_dropdown['values'] = options
        else:
            self.counterparty_dropdown['values'] = []

    def generate_report(self):
        """Generate a filtered and collated Markdown report with clear document separators."""
        counterparty = self.counterparty_var.get()
        start_date = self.start_date_picker.get()
        end_date = self.end_date_picker.get()

        if not counterparty and not start_date and not end_date:
            messagebox.showerror("Error", "Please provide at least one filter.")
            return

        # Validate date inputs
        try:
            start_date_obj = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
            end_date_obj = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD.")
            return

        filtered_docs = []

        # Filter Markdown files
        for root, _, files in os.walk(OUTPUT_FOLDER):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    counterparty_name = os.path.basename(root)

                    # Filter by counterparty
                    if counterparty and counterparty != counterparty_name:
                        continue

                    # Extract and parse date from filename
                    date_match = re.search(r'(20\d{2}[01]\d[0-3]\d)', file)
                    if date_match:
                        file_date = datetime.strptime(date_match.group(1), "%Y%m%d")  # Parse YYYYMMDD

                        # Apply date range filters
                        if start_date_obj and file_date < start_date_obj:
                            continue
                        if end_date_obj and file_date > end_date_obj:
                            continue

                    filtered_docs.append(file_path)

        if not filtered_docs:
            self.logs_text.insert(tk.END, "No matching files found.\n")
            messagebox.showinfo("No Matches", "No matching files found for the filters.")
            return

        # Prompt the user for a save location
        save_path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown Files", "*.md")],
            title="Save Collated Report As"
        )

        if not save_path:
            self.logs_text.insert(tk.END, "Save operation canceled.\n")
            return

        # Collate filtered Markdown files into a single file
        try:
            with open(save_path, "w", encoding="utf-8") as report:
                for idx, doc_path in enumerate(filtered_docs, start=1):
                    with open(doc_path, "r", encoding="utf-8") as md_file:
                        content = md_file.read()

                        # Add a clear document separator
                        report.write(f"# Document {idx}: {os.path.basename(doc_path)}\n")
                        report.write("---\n\n")
                        report.write(content + "\n\n")
                        report.write("---\n\n")

            self.logs_text.insert(tk.END, f"Collated report saved to: {save_path}\n")
            messagebox.showinfo("Success", f"Collated report saved to:\n{save_path}")

        except Exception as e:
            self.logs_text.insert(tk.END, f"Error saving report: {e}\n")
            messagebox.showerror("Error", f"Failed to save the report: {e}")

    def reset_data(self):
        """Reset the output_markdown folder and metadata."""
        for root, dirs, files in os.walk(OUTPUT_FOLDER, topdown=False):
            for file in files:
                os.remove(os.path.join(root, file))
            for dir in dirs:
                os.rmdir(os.path.join(root, dir))
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)

        metadata = {"processed_files": [], "documents": []}
        with open(METADATA_FILE, "w") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=4)

        self.logs_text.insert(tk.END, "Data has been reset.\n")
        messagebox.showinfo("Reset Completed", "All data has been cleared.")

# Run the GUI
if __name__ == "__main__":
    root = tk.Tk()
    app = PDFProcessingGUI(root)
    root.mainloop()
