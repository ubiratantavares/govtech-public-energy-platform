from langchain_community.document_loaders import PyPDFLoader
import os

def extract_text(filepath):
    try:
        loader = PyPDFLoader(filepath)
        pages = loader.load()
        # Extract first 3 pages
        text = ""
        for i, p in enumerate(pages):
            if i < 3:
                text += p.page_content + "\n"
        return text
    except Exception as e:
        return f"Error reading {filepath}: {str(e)}"

if __name__ == "__main__":
    base_path = "docs/pdf/documentos"
    files = [
        "dissertacao - gestao de energia em instituicoes publicas.pdf",
        "artigo - automatizacao da gestao de faturas de energia eletrica.pdf",
        "gestao-energia-guia-nbr-iso-50001.pdf",
        "Manual_analise_faturas_de_energia_rev.pdf",
        "artificial neural networks to predict the power output of a PV.pdf"
    ]
    
    for f in files:
        full_path = os.path.join(base_path, f)
        if os.path.exists(full_path):
            print(f"--- START OF {f} ---")
            print(extract_text(full_path))
            print(f"--- END OF {f} ---")
        else:
            print(f"File not found: {full_path}")
