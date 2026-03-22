
import re
import os
from fpdf import FPDF
from fpdf.enums import XPos, YPos

class TechnicalPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 12)
        self.set_text_color(20, 50, 80) # Darker header
        self.cell(0, 10, 'Kubeflow Agentic RAG - Technical Architectural Reference', 
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f'Page {self.page_no()}', 
                  new_x=XPos.RIGHT, new_y=YPos.TOP, align='C')

def safe_encode(text):
    # Map common high-unicode characters to latin-1 or equivalent
    # This prevents the FPDFUnicodeEncodingException without losing too much content
    replacements = {
        '\u2014': '-', '\u2013': '-', '\u201c': '"', '\u201d': '"', 
        '\u2018': "'", '\u2019': "'", '\u2026': '...', '\u2212': '-', 
        '\u00a0': ' ', '\u2705': '[OK]', '\u274c': '[FAIL]', '\u1f680': '[INFO]',
        '\u2728': '*', '\u26a0\ufe0f': '[WARN]', '\u231b': '[WAIT]',
        '\u27a1': '->', '\ud83d': '', '\udc4d': '[+1]', '\u2705': '[DONE]',
        '✅': '[OK]', '🚀': '[RUN]', '🎯': '[GOAL]', '🛡️': '[SEC]',
        '🔍': '[SEARCH]', '⚙️': '[CONFIG]', '⚠️': '[WARN]', '❌': '[ERROR]',
        '🔴': '[FAIL]', '🟢': '[PASS]', '🟡': '[WARN]', '🟠': '[INFO]',
        '⭐': '[STAR]', '📝': '[NOTE]', '💡': '[TIP]'
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    
    # Final safety: encode to latin-1, replace errors with '?'
    # This ensures FPDF won't crash even if there's a weird character left
    return text.encode('latin-1', 'replace').decode('latin-1')

def parse_dataset_robustly(input_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by Q&A entries
    entries = re.split(r'\n(?=### Q\d+)', content)
    technical_manual = []
    
    for entry in entries:
        if not entry.strip() or '### Q' not in entry:
            continue
            
        lines = entry.split('\n')
        title = ""
        narrative = []
        specs = []
        is_narrative = False
        is_specs = False
        
        for line in lines:
            line = line.strip()
            if not line: continue
            
            # Extract title
            if line.startswith('### Q'):
                title = re.sub(r'### Q\d+: ', '', line)
                continue
                
            # Detect sections
            if '**Ground Truth Answer**' in line:
                is_narrative = True
                is_specs = False
                # Remove the actual label from beginning if it exists
                line = re.sub(r'- \*\*Ground Truth Answer\*\*: ', '', line)
                narrative.append(line)
                continue
            elif '**Key Assertions**' in line:
                is_narrative = False
                is_specs = True
                continue
            elif '**Hallucination Traps**' in line:
                is_narrative = False
                is_specs = False
                continue
            elif any(marker in line for marker in ['- **Category**:', '- **Difficulty**:', '- **Requires Tool Call**:', '- **Source File(s)**:']):
                continue # Skip metadata
            
            # Collect content based on state
            if is_narrative:
                narrative.append(line)
            elif is_specs:
                specs.append(line)
                
        if title:
            technical_manual.append({
                "title": safe_encode(title),
                "narrative": safe_encode("\n".join(narrative)),
                "specifications": safe_encode("\n".join(specs))
            })
            
    return technical_manual

def generate_pdf(input_file, output_file):
    entries = parse_dataset_robustly(input_file)
    
    pdf = TechnicalPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title Page
    pdf.set_font("helvetica", "B", 26)
    pdf.ln(60)
    pdf.set_text_color(20, 50, 80)
    pdf.cell(0, 20, "Kubeflow Agentic RAG", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
    pdf.set_font("helvetica", "B", 18)
    pdf.set_text_color(50, 100, 150)
    pdf.cell(0, 15, "Complete Technical Documentation & Reference", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
    
    pdf.set_font("helvetica", "I", 11)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(20)
    pdf.multi_cell(0, 8, "This manual serves as a high-density primary source for the Kubeflow Documentation Agent. It captures all architectural designs, implementation details, ETL pipelines, and security configurations. Optimized for chunking in RAG pipelines.", align='C')
    
    pdf.add_page()
    
    current_chapter = ""
    for entry in entries:
        # Check for page break overlap
        if pdf.get_y() > 240:
            pdf.add_page()
            
        # Section Header
        pdf.set_font("helvetica", "B", 14)
        pdf.set_text_color(20, 50, 80) 
        pdf.multi_cell(0, 10, entry["title"])
        pdf.ln(2)
        
        # Narrative Content (Ground Truth Answer converted)
        if entry["narrative"]:
            pdf.set_font("helvetica", "", 11)
            pdf.set_text_color(30, 30, 30)
            pdf.multi_cell(0, 6, entry["narrative"])
            pdf.ln(3)
        
        # Technical Specifications (Key Assertions converted)
        if entry["specifications"]:
            pdf.set_font("helvetica", "B", 10)
            pdf.set_text_color(80, 80, 80)
            pdf.cell(0, 5, "TECHNICAL SPECIFICATIONS:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.set_font("helvetica", "", 10)
            pdf.set_text_color(50, 50, 50)
            pdf.multi_cell(0, 5, entry["specifications"])
            pdf.ln(3)
        
        pdf.ln(5)
        # Separator Line
        pdf.set_draw_color(220, 220, 220)
        pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + 190, pdf.get_y())
        pdf.ln(8)
        
    pdf.output(output_file)
    print(f"PDF Successfully Generated: {output_file} (Total Entries: {len(entries)})")

if __name__ == "__main__":
    generate_pdf('KUBEFLOW_BENCHMARK_FULL_DATASET.md', 'KUBEFLOW_FINAL_TECH_REFERENCE.pdf')
