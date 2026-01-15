import os
import re
from jinja2 import Template

def markdown_to_latex(text):
    if not text:
        return ""
    
    # Remove main title (# Title) as it will be handled by template or manually
    # Actually, let's convert # to \chapter, ## to \section, etc.
    
    lines = text.split('\n')
    latex_lines = []
    
    itemize_open = False
    enumerate_open = False
    
    for line in lines:
        line = line.strip()
        
        # Headers
        if line.startswith('# '):
            line = f"\\chapter{{{line[2:]}}}"
        elif line.startswith('## '):
            line = f"\\section{{{line[3:]}}}"
        elif line.startswith('### '):
            line = f"\\subsection{{{line[4:]}}}"
        elif line.startswith('#### '):
            line = f"\\subsubsection{{{line[5:]}}}"
            
        # Lists
        if line.startswith('* ') or line.startswith('- '):
            if not itemize_open:
                latex_lines.append("\\begin{itemize}")
                itemize_open = True
            line = f"\\item {line[2:]}"
        else:
            if itemize_open:
                latex_lines.append("\\end{itemize}")
                itemize_open = False
                
        if re.match(r'^\d+\.\s', line):
            if not enumerate_open:
                latex_lines.append("\\begin{enumerate}")
                enumerate_open = True
            line = re.sub(r'^\d+\.\s', '\\item ', line)
        else:
            if enumerate_open:
                latex_lines.append("\\end{enumerate}")
                enumerate_open = False

        # Bold
        line = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', line)
        # Italics
        line = re.sub(r'\*(.*?)\*', r'\\textit{\1}', line)
        
        # Escape special LaTeX chars (simple version)
        # line = line.replace('%', '\\%') # Be careful not to break comments if any, but md shouldn't have latex comments
        # Let's assume content is safe-ish or just handle % and $
        line = line.replace('$', '\\$').replace('%', '\\%').replace('_', '\\_')
        
        # Restore commands we just broke (like \chapter, \textbf)
        # This is a hacky way. Better to escape first then apply formatting.
        # But since we applied formatting first, we need to fix the backslashes of the commands.
        # Actually, let's reverse: Escape first, then format.
        
        latex_lines.append(line)
        
    if itemize_open:
        latex_lines.append("\\end{itemize}")
    if enumerate_open:
        latex_lines.append("\\end{enumerate}")
        
    return '\n'.join(latex_lines)

def robust_markdown_to_latex(text):
    # 1. Escape special characters
    # We need to be careful not to escape characters that will be used for formatting (like * or #)
    # So we process line by line
    
    lines = text.split('\n')
    latex_lines = []
    
    itemize_open = False
    enumerate_open = False
    
    for line in lines:
        original_line = line
        line = line.strip()
        
        # Detect Header Level
        header_level = 0
        if line.startswith('# '): header_level = 1
        elif line.startswith('## '): header_level = 2
        elif line.startswith('### '): header_level = 3
        elif line.startswith('#### '): header_level = 4
        
        clean_line = line.lstrip('#').strip()
        
        # Detect List
        is_itemize = line.startswith('* ') or line.startswith('- ')
        is_enumerate = re.match(r'^\d+\.\s', line)
        
        if is_itemize: clean_line = line[2:].strip()
        if is_enumerate: clean_line = re.sub(r'^\d+\.\s', '', line).strip()
        
        # Escape special chars in content
        # Chars to escape: %, $, _, &, # (if not header), { }
        # We do this BEFORE applying bold/italic regex
        chars_to_escape = ['%', '$', '_', '&'] # #, {, } are tricky
        for char in chars_to_escape:
            clean_line = clean_line.replace(char, '\\' + char)
            
        # Apply Bold/Italic
        clean_line = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', clean_line)
        clean_line = re.sub(r'\*(.*?)\*', r'\\textit{\1}', clean_line)
        
        # Reconstruct Line
        final_line = clean_line
        
        if header_level == 1: final_line = f"\\chapter{{{clean_line}}}"
        elif header_level == 2: final_line = f"\\section{{{clean_line}}}"
        elif header_level == 3: final_line = f"\\subsection{{{clean_line}}}"
        elif header_level == 4: final_line = f"\\subsubsection{{{clean_line}}}"
        
        # Handle Lists State
        if is_itemize:
            if not itemize_open:
                latex_lines.append("\\begin{itemize}")
                itemize_open = True
            final_line = f"\\item {clean_line}"
        elif itemize_open:
            latex_lines.append("\\end{itemize}")
            itemize_open = False
            
        if is_enumerate:
            if not enumerate_open:
                latex_lines.append("\\begin{enumerate}")
                enumerate_open = True
            final_line = f"\\item {clean_line}"
        elif enumerate_open:
            latex_lines.append("\\end{enumerate}")
            enumerate_open = False
            
        # Paragraphs (empty lines)
        if not line:
            final_line = ""
            
        latex_lines.append(final_line)

    if itemize_open: latex_lines.append("\\end{itemize}")
    if enumerate_open: latex_lines.append("\\end{enumerate}")
    
    return '\n'.join(latex_lines)

def generate_tcc():
    base_path = "docs/projeto"
    files = {
        "capitulo_1": "capitulo_1_introducao.md",
        "capitulo_2": "capitulo_2_fundamentacao.md",
        "capitulo_3": "capitulo_3_metodologia.md",
        "capitulo_4": "capitulo_4_desenvolvimento.md",
        "referencias": "referencias.md"
    }
    
    context = {}
    
    for key, filename in files.items():
        path = os.path.join(base_path, filename)
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Remove first line if it is a Title (e.g. # 1. INTRODUÇÃO) to avoid double titles if template handles it
                # But our template expects the content to define chapters.
                # Our markdown files start with # 1. INTRODUÇÃO, which maps to \chapter{1. INTRODUÇÃO}
                # This is fine.
                context[key] = robust_markdown_to_latex(content)
        else:
            print(f"Warning: {filename} not found.")
            context[key] = f"% Arquivo {filename} não encontrado."

    # Read Template
    template_path = os.path.join(base_path, "template_tcc.tex")
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
        
    template = Template(template_content)
    rendered_latex = template.render(context)
    
    output_path = os.path.join(base_path, "tcc_completo.tex")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(rendered_latex)
        
    print(f"TCC gerado em: {output_path}")

if __name__ == "__main__":
    generate_tcc()
