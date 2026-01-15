from langchain_community.document_loaders import PyPDFLoader
import os

def extract_text(filepath):
    try:
        loader = PyPDFLoader(filepath)
        pages = loader.load()
        # Extract first few pages to get the scope/summary and some middle pages for details
        # Reading everything might be too much output.
        text = ""
        for i, p in enumerate(pages):
            if i < 5 or (i > 10 and i < 15): # Sample pages
                text += p.page_content + "\n"
        return text
    except Exception as e:
        return f"Error reading {filepath}: {str(e)}"

if __name__ == "__main__":
    files = [
        "docs/pdf/abnt_nbr/ABNT NBR 16883.pdf",
        "docs/pdf/abnt_nbr/ABNT NBR ISO 50001.pdf",
        "docs/pdf/abnt_nbr/ABNT NBR ISO 50002.pdf",
        "docs/pdf/abnt_nbr/ABNT NBR ISO 50006.pdf"
    ]
    
    for f in files:
        if os.path.exists(f):
            print(f"--- START OF {os.path.basename(f)} ---")
            print(extract_text(f))
            print(f"--- END OF {os.path.basename(f)} ---")
        else:
            print(f"File not found: {f}")
