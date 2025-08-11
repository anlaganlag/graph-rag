#!/usr/bin/env python3
"""
PDF to Markdown batch converter with hybrid backend selection.
- Default: markitdown (deterministic, fast) for digital PDFs
- Fallback: markpdfdown (LLM-based) for low-yield or complex PDFs
Preserves original document language by default.
"""

import sys
import os
import argparse
from pathlib import Path
from pdf_to_md import convert

def convert_pdf_to_markdown(pdf_path: str, output_path: str, backend: str = "auto") -> bool:
    pdf_file = Path(pdf_path)
    if not pdf_file.exists():
        print(f"Error: PDF file not found: {pdf_path}")
        return False

    print(f"Converting {pdf_file.name} using backend={backend}...")
    md_text, stats = convert(str(pdf_file), backend=backend)

    # Write output
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_bytes = md_text.encode('utf-8', errors='ignore')
    with open(output_file, 'wb') as f:
        f.write(output_bytes)

    if stats.get('stderr'):
        print(f"STDERR: {stats['stderr']}")

    print(f"Wrote {len(output_bytes)} bytes to {output_file} (backend_used={stats.get('backend_used')}, fell_back={stats.get('fell_back')})")

    if stats.get('returncode', 0) != 0 or len(output_bytes) == 0:
        print(f"Warning: Process returned code {stats.get('returncode')} or empty output")
        return False

    return True

def main():
    parser = argparse.ArgumentParser(description='Convert PDFs to Markdown with hybrid backend')
    parser.add_argument('--backend', choices=['auto', 'markitdown', 'markpdfdown'], default='auto')
    parser.add_argument('--keep-images', action='store_true', help='Keep page images and generate an index at document end')
    args = parser.parse_args()

    # Ensure output directory exists
    os.makedirs('output/markdown', exist_ok=True)

    # Convert both PDFs
    pdfs = [
        ('AIA FlexiAchieverSavingsPlan_tc-活享儲蓄計劃.pdf', 'output/markdown/AIA_FlexiAchieverSavingsPlan_tc.md'),
        ('RoyalFortune_Product Brochure_EN.pdf', 'output/markdown/RoyalFortune_Product_Brochure_EN.md')
    ]

    results = []
    for pdf_path, output_path in pdfs:
        success = convert_pdf_to_markdown(pdf_path, output_path, backend=args.backend)
        results.append((pdf_path, output_path, success))
        print(f"{'✓' if success else '✗'} {pdf_path} -> {output_path}")
        print("-" * 50)

    # Summary
    print("\nConversion Summary:")
    for pdf_path, output_path, success in results:
        status = "SUCCESS" if success else "FAILED"
        print(f"  {status}: {pdf_path}")

    return all(success for _, _, success in results)

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
