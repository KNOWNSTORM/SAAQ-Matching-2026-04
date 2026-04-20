"""
DOCX to Markdown Extraction Tool for SAAQ Candidate Analysis

PURPOSE:
--------
Reliably extract all content from candidate CVs (DOCX format) into clean Markdown.
This serves as a quality assurance step to ensure no information is lost when 
manually creating JSON profiles from CVs.

USAGE:
------
python Analysis/extract_cv_to_md.py <path_to_docx>

Example:
python Analysis/extract_cv_to_md.py Analysis/candidates/CV_Amani_Sbaa_SAAQ_FR.docx

OUTPUT:
-------
Creates a .md file in the same directory as the input DOCX with identical basename.
Example: CV_Amani_Sbaa_SAAQ_FR.docx → CV_Amani_Sbaa_SAAQ_FR.md

WORKFLOW INTEGRATION:
---------------------
1. Extract CV to Markdown using this tool
2. Review Markdown to understand full candidate profile
3. Create JSON profile using template.json
4. Cross-reference JSON against Markdown to verify no information loss
5. Run scoring engine with confidence

RELIABILITY FEATURES:
---------------------
- Preserves all text content including headers, paragraphs, lists
- Maintains document structure (headings, sections)
- Handles tables (converts to Markdown table format)
- Preserves formatting hints (bold → **text**, italic → *text*)
- UTF-8 encoding for French characters (é, è, à, etc.)
- Error handling for corrupted/protected documents
"""

import sys
import os
from pathlib import Path
from docx import Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph


def extract_paragraph_text(paragraph):
    """
    Extract text from paragraph with formatting hints.
    
    Returns:
        str: Formatted text with Markdown syntax for bold/italic
    """
    text_parts = []
    
    for run in paragraph.runs:
        text = run.text
        if not text.strip():
            continue
            
        # Apply formatting
        if run.bold and run.italic:
            text = f"***{text}***"
        elif run.bold:
            text = f"**{text}**"
        elif run.italic:
            text = f"*{text}*"
            
        text_parts.append(text)
    
    return ''.join(text_parts)


def extract_table_to_markdown(table):
    """
    Convert DOCX table to Markdown table format.
    
    Returns:
        str: Markdown-formatted table
    """
    if not table.rows:
        return ""
    
    lines = []
    
    # Extract all rows
    for i, row in enumerate(table.rows):
        cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
        lines.append("| " + " | ".join(cells) + " |")
        
        # Add separator after first row (header)
        if i == 0:
            separators = ["---"] * len(cells)
            lines.append("| " + " | ".join(separators) + " |")
    
    return "\n".join(lines)


def get_heading_level(paragraph):
    """
    Determine heading level from paragraph style.
    
    Returns:
        int: Heading level (1-6) or 0 if not a heading
    """
    style_name = paragraph.style.name.lower()
    
    if 'heading 1' in style_name or 'titre 1' in style_name:
        return 1
    elif 'heading 2' in style_name or 'titre 2' in style_name:
        return 2
    elif 'heading 3' in style_name or 'titre 3' in style_name:
        return 3
    elif 'heading 4' in style_name or 'titre 4' in style_name:
        return 4
    elif 'heading 5' in style_name or 'titre 5' in style_name:
        return 5
    elif 'heading 6' in style_name or 'titre 6' in style_name:
        return 6
    
    return 0


def extract_docx_to_markdown(docx_path):
    """
    Main extraction function: DOCX → Markdown
    
    Args:
        docx_path (str): Path to input DOCX file
        
    Returns:
        str: Markdown-formatted content
        
    Raises:
        FileNotFoundError: If DOCX file doesn't exist
        Exception: For document reading errors
    """
    if not os.path.exists(docx_path):
        raise FileNotFoundError(f"DOCX file not found: {docx_path}")
    
    try:
        doc = Document(docx_path)
    except Exception as e:
        raise Exception(f"Failed to read DOCX file: {e}")
    
    markdown_lines = []
    markdown_lines.append(f"# CV Extraction: {Path(docx_path).stem}\n")
    markdown_lines.append(f"**Source:** `{docx_path}`\n")
    markdown_lines.append(f"**Extracted:** {Path(__file__).name}\n")
    markdown_lines.append("---\n")
    
    # Process document elements in order
    for element in doc.element.body:
        # Handle paragraphs
        if isinstance(element, CT_P):
            paragraph = Paragraph(element, doc)
            
            # Check if it's a heading
            heading_level = get_heading_level(paragraph)
            if heading_level > 0:
                text = extract_paragraph_text(paragraph)
                if text.strip():
                    markdown_lines.append(f"\n{'#' * heading_level} {text}\n")
            else:
                # Regular paragraph
                text = extract_paragraph_text(paragraph)
                if text.strip():
                    markdown_lines.append(f"{text}\n")
        
        # Handle tables
        elif isinstance(element, CT_Tbl):
            table = Table(element, doc)
            table_md = extract_table_to_markdown(table)
            if table_md:
                markdown_lines.append(f"\n{table_md}\n")
    
    return '\n'.join(markdown_lines)


def main():
    """
    CLI entry point
    """
    if len(sys.argv) != 2:
        print("Usage: python extract_cv_to_md.py <path_to_docx>")
        print("\nExample:")
        print("  python Analysis/extract_cv_to_md.py Analysis/candidates/CV_Amani_Sbaa_SAAQ_FR.docx")
        sys.exit(1)
    
    docx_path = sys.argv[1]
    
    try:
        # Extract content
        print(f"Extracting: {docx_path}")
        markdown_content = extract_docx_to_markdown(docx_path)
        
        # Generate output path
        docx_file = Path(docx_path)
        md_path = docx_file.with_suffix('.md')
        
        # Write Markdown file
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        print(f"[OK] Extraction complete: {md_path}")
        print(f"  Lines: {len(markdown_content.splitlines())}")
        print(f"  Size: {len(markdown_content)} characters")
        
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Extraction failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

# Made with Bob
