"""
surya_ocr.py - Batch PDF OCR processor using remote Surya OCR (GCP GPU VM)

Walks an input folder (with category subfolders), runs OCR on every PDF via
the remote Surya OCR service, and saves a .txt file (same name as the PDF)
in a mirrored output folder structure.

Usage:
    python surya_ocr.py <input_folder> [output_folder] [options]

Examples:
    python surya_ocr.py ./documents
    python surya_ocr.py ./documents ./ocr_results
    python surya_ocr.py ./documents ./ocr_results --dpi 300
    python surya_ocr.py ./documents --languages en hi mr
"""

import sys
import os
import argparse
from pathlib import Path

# Make sure project modules (config, ocr_engine) are importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import OCR_SERVER_URL, OCR_TIMEOUT, OCR_BATCH_SIZE, OCR_LANGUAGES


# ---------------------------------------------------------------------------
# PDF → Images
# ---------------------------------------------------------------------------

def pdf_to_images(pdf_path, dpi=200):
    """
    Convert every page of a PDF to a PIL RGB Image using pypdfium2.

    Args:
        pdf_path: Path-like object or str pointing to the PDF file.
        dpi:      Render resolution. 200 is fast; 300 is sharper for small text.

    Returns:
        list[PIL.Image.Image]: One image per page, in order.
    """
    import pypdfium2 as pdfium

    images = []
    scale = dpi / 72  # pypdfium2 uses 72 as base DPI

    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        for page_index in range(len(pdf)):
            page = pdf[page_index]
            bitmap = page.render(scale=scale, rotation=0)
            pil_image = bitmap.to_pil()
            if pil_image.mode != "RGB":
                pil_image = pil_image.convert("RGB")
            images.append(pil_image)
            page.close()
    finally:
        pdf.close()

    return images


# ---------------------------------------------------------------------------
# Single-PDF processor
# ---------------------------------------------------------------------------

def process_pdf(pdf_path, ocr_engine, dpi=200, batch_size=3, languages=None):
    """
    Run OCR on a single PDF and return the full extracted text.

    Pages are sent to the remote OCR server in batches for efficiency.

    Args:
        pdf_path:   Path to the PDF file.
        ocr_engine: Initialized RemoteOCREngine instance.
        dpi:        Rendering DPI passed to pdf_to_images().
        batch_size: Number of pages sent per batch request.
        languages:  List of language codes, e.g. ['en', 'hi'].

    Returns:
        str: Extracted text from all pages joined with page-break markers.
    """
    if languages is None:
        languages = ["en", "hi"]

    print(f"  Converting PDF to images (DPI={dpi})...")
    images = pdf_to_images(pdf_path, dpi=dpi)
    total_pages = len(images)

    if total_pages == 0:
        print("  WARNING: PDF has no renderable pages.")
        return ""

    print(f"  {total_pages} page(s) found")

    page_texts = []

    for batch_start in range(0, total_pages, batch_size):
        batch_end = min(batch_start + batch_size, total_pages)
        batch = images[batch_start:batch_end]

        print(f"  OCR pages {batch_start + 1}–{batch_end} / {total_pages}...", end=" ", flush=True)

        if len(batch) == 1:
            result = ocr_engine.extract_text(batch[0], languages)
            page_texts.append(result["text"])
            conf = result.get("confidence", 0.0)
            print(f"(confidence: {conf:.2f})")
        else:
            results = ocr_engine.extract_text_batch(batch, languages)
            for r in results:
                page_texts.append(r["text"])
            avg_conf = sum(r.get("confidence", 0.0) for r in results) / len(results)
            print(f"(avg confidence: {avg_conf:.2f})")

    # Join non-empty pages with a clear separator
    full_text = "\n\n--- Page Break ---\n\n".join(
        text for text in page_texts if text.strip()
    )
    return full_text


# ---------------------------------------------------------------------------
# Folder walker
# ---------------------------------------------------------------------------

def process_folder(input_folder, output_folder, ocr_engine, dpi=200, batch_size=3, languages=None):
    """
    Walk input_folder, OCR every PDF, save .txt files to output_folder
    preserving the subfolder (category) structure.

    Already-processed files are skipped automatically.
    """
    if languages is None:
        languages = ["en", "hi"]

    input_path = Path(input_folder).resolve()
    output_path = Path(output_folder).resolve()

    # Collect all PDFs (case-insensitive .pdf)
    pdf_files = sorted(
        p for p in input_path.rglob("*")
        if p.suffix.lower() == ".pdf"
    )

    if not pdf_files:
        print(f"\nNo PDF files found in: {input_path}")
        return

    print(f"\nFound {len(pdf_files)} PDF file(s) under: {input_path}")
    print(f"Output folder:                         {output_path}\n")

    success_count = 0
    skip_count = 0
    fail_count = 0

    for idx, pdf_file in enumerate(pdf_files, 1):
        relative = pdf_file.relative_to(input_path)
        out_file = output_path / relative.with_suffix(".txt")

        print(f"[{idx}/{len(pdf_files)}] {relative}")

        # Skip already-processed
        if out_file.exists():
            print(f"  Already processed — skipping.\n")
            skip_count += 1
            continue

        # Ensure output directory exists
        out_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            text = process_pdf(
                pdf_path=pdf_file,
                ocr_engine=ocr_engine,
                dpi=dpi,
                batch_size=batch_size,
                languages=languages,
            )

            if text.strip():
                out_file.write_text(text, encoding="utf-8")
                print(f"  Saved → {out_file}\n")
                success_count += 1
            else:
                note = "[No text extracted — PDF may be blank, image-only without content, or corrupt.]"
                out_file.write_text(note, encoding="utf-8")
                print(f"  WARNING: No text extracted. Placeholder saved.\n")
                fail_count += 1

        except Exception as exc:
            print(f"  ERROR processing {pdf_file.name}: {exc}\n")
            fail_count += 1

    # Summary
    print("=" * 60)
    print(f"Done!  Total PDFs: {len(pdf_files)}")
    print(f"  Successful : {success_count}")
    if skip_count:
        print(f"  Skipped    : {skip_count}  (already processed)")
    if fail_count:
        print(f"  Failed     : {fail_count}")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Batch PDF OCR using remote Surya OCR (GCP GPU VM)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "input_folder",
        help="Root folder containing PDFs / category subfolders",
    )
    parser.add_argument(
        "output_folder",
        nargs="?",
        default="./ocr_output",
        help="Where to save .txt files (default: ./ocr_output)",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=200,
        help="PDF render DPI — higher = sharper but slower (default: 200)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=OCR_BATCH_SIZE,
        help=f"Pages per batch request to OCR server (default: {OCR_BATCH_SIZE})",
    )
    parser.add_argument(
        "--languages",
        nargs="+",
        default=OCR_LANGUAGES,
        metavar="LANG",
        help=f"OCR language codes (default: {OCR_LANGUAGES})",
    )
    parser.add_argument(
        "--ocr-url",
        default=OCR_SERVER_URL,
        help=f"Remote OCR server URL (default: {OCR_SERVER_URL})",
    )

    args = parser.parse_args()

    # Validate input folder
    if not os.path.isdir(args.input_folder):
        print(f"ERROR: Input folder not found: {args.input_folder}")
        sys.exit(1)

    # Banner
    print("=" * 60)
    print("Surya OCR — Batch PDF Processor")
    print("=" * 60)
    print(f"OCR server : {args.ocr_url}")
    print(f"Input      : {Path(args.input_folder).resolve()}")
    print(f"Output     : {Path(args.output_folder).resolve()}")
    print(f"Languages  : {args.languages}")
    print(f"Batch size : {args.batch_size} pages/request")
    print(f"DPI        : {args.dpi}")
    print()

    # Connect to remote OCR server
    from ocr_engine import RemoteOCREngine

    ocr = RemoteOCREngine(args.ocr_url, timeout=OCR_TIMEOUT)

    if not ocr.initialized:
        print(f"\nERROR: Cannot connect to OCR server at {args.ocr_url}")
        print("\nIs the OCR VM running? Start it with:")
        print("  gcloud compute instances start document-ocr-server --zone=asia-south1-a")
        print("\nThen verify the service is up:")
        print("  python test_remote_ocr.py")
        sys.exit(1)

    print("Connected to remote OCR server!\n")

    # Run
    process_folder(
        input_folder=args.input_folder,
        output_folder=args.output_folder,
        ocr_engine=ocr,
        dpi=args.dpi,
        batch_size=args.batch_size,
        languages=args.languages,
    )


if __name__ == "__main__":
    main()
