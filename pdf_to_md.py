import os
import sys
import subprocess
from pathlib import Path


def _run_markitdown(pdf_path: str) -> bytes:
    """Run markitdown CLI to convert a PDF to Markdown and return stdout bytes.

    Uses: python -m markitdown <pdf_path>
    """
    # Prefer running as module to avoid PATH issues
    result = subprocess.run(
        [sys.executable, "-m", "markitdown", pdf_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return result.stdout, result.stderr, result.returncode


def _run_markpdfdown(pdf_path: str, start_page: int | None = None, end_page: int | None = None) -> bytes:
    """Run local markpdfdown/main.py by piping PDF bytes to stdin and return stdout bytes.
    Preserves original language per main.py prompt (Executor task A2.1 ensures this).
    """
    script_path = Path("markpdfdown/main.py")
    if not script_path.exists():
        raise FileNotFoundError(f"markpdfdown not found at {script_path.resolve()}")

    with open(pdf_path, "rb") as f:
        pdf_data = f.read()

    cmd = [sys.executable, str(script_path)]
    if start_page is not None and end_page is not None:
        cmd.extend([str(start_page), str(end_page)])
    elif end_page is not None:
        cmd.append(str(end_page))

    env = os.environ.copy()
    env.setdefault("MARKPDFDOWN_KEEP_OUTPUT", "1")  # keep images for indexing
    result = subprocess.run(
        cmd,
        input=pdf_data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        env=env,
    )
    return result.stdout, result.stderr, result.returncode


def convert(
    pdf_path: str,
    backend: str = "auto",
    start_page: int | None = None,
    end_page: int | None = None,
    min_chars_threshold: int = 200,
    keep_images: bool = False,
) -> tuple[str, dict]:
    """Convert a PDF to Markdown using selected backend.

    - backend: "auto" | "markitdown" | "markpdfdown"
    - Returns (markdown_text, stats)
      stats includes: {backend_used, returncode, stderr, bytes, fell_back}
    """
    pdf_file = Path(pdf_path)
    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    tried = []
    fell_back = False

    def run_markitdown_first() -> tuple[str, dict]:
        nonlocal fell_back
        md_bytes, err_bytes, rc = _run_markitdown(str(pdf_file))
        md_text = md_bytes.decode("utf-8", errors="ignore")
        if rc == 0 and len(md_text.strip()) >= min_chars_threshold:
            return md_text, {
                "backend_used": "markitdown",
                "returncode": rc,
                "stderr": err_bytes.decode("utf-8", errors="ignore"),
                "bytes": len(md_bytes),
                "fell_back": fell_back,
            }
        # else, indicate fallback
        fell_back = True
        return None, {
            "backend_used": "markitdown",
            "returncode": rc,
            "stderr": err_bytes.decode("utf-8", errors="ignore"),
            "bytes": len(md_bytes),
            "fell_back": fell_back,
        }

    def run_markpdfdown_now() -> tuple[str, dict]:
        md_bytes, err_bytes, rc = _run_markpdfdown(str(pdf_file), start_page, end_page)
        md_text = md_bytes.decode("utf-8", errors="ignore")
        return md_text, {
            "backend_used": "markpdfdown",
            "returncode": rc,
            "stderr": err_bytes.decode("utf-8", errors="ignore"),
            "bytes": len(md_bytes),
            "fell_back": fell_back,
        }

    def _postprocess(markdown_text: str, stderr_text: str, backend_used: str) -> tuple[str, dict]:
        # Deduplicate consecutive identical lines
        lines = markdown_text.splitlines()
        deduped = []
        prev = None
        for line in lines:
            if line.strip() == prev:
                continue
            deduped.append(line)
            prev = line.strip()

        # Remove running headers/footers except first occurrence
        import re
        header_patterns = [
            re.compile(r"^#?\s*.+\|\s*\d+\s*$"),  # e.g., 儲蓄及退休收入 | 14
            re.compile(r"^#?\s*活享儲蓄計劃\s*$"),
            re.compile(r"^#?\s*Royal\s*Fortune\s*$", re.IGNORECASE),
        ]
        seen_header = set()
        cleaned = []
        for line in deduped:
            stripped = line.strip()
            matched = False
            for pat in header_patterns:
                if pat.match(stripped):
                    key = pat.pattern
                    if key in seen_header:
                        matched = True
                        break
                    seen_header.add(key)
                    # keep the first occurrence
                    break
            if not matched:
                cleaned.append(line)

        text = "\n".join(cleaned)
        stats_extra = {"dedup_removed": len(lines) - len(cleaned)}

        # Optional image index generation (only for markpdfdown backend)
        if keep_images and backend_used == "markpdfdown":
            # Parse OUTPUT_DIR from stderr
            out_dir = None
            for raw_line in stderr_text.splitlines():
                if "OUTPUT_DIR:" in raw_line:
                    out_dir = raw_line.split("OUTPUT_DIR:", 1)[1].strip()
                    break
            if out_dir and os.path.isdir(out_dir):
                from shutil import copy2
                src_dir = Path(out_dir)
                image_files = sorted(
                    [p for p in src_dir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png") and p.name.startswith("page_")]
                )
                assets_dir = Path("output") / "assets" / pdf_file.stem
                assets_dir.mkdir(parents=True, exist_ok=True)
                links = []
                for idx, img in enumerate(image_files, start=1):
                    target = assets_dir / img.name
                    try:
                        copy2(img, target)
                    except Exception:
                        continue
                    rel_path = f"assets/{pdf_file.stem}/{img.name}"
                    rel_path = rel_path.replace("\\", "/")
                    links.append(f"- [Page {idx}]({rel_path})")

                if links:
                    text += "\n\n---\n<!-- images index -->\n" + "\n".join(links) + "\n"
                    stats_extra["images_indexed"] = len(links)

        return text, stats_extra

    if backend == "markitdown":
        md_text, stats = run_markitdown_first()
        if md_text is None:
            # Even if requested explicitly, if result is empty/low yield, try markpdfdown
            md_text, stats = run_markpdfdown_now()
        post_md, extra = _postprocess(md_text or "", stats.get("stderr", ""), stats.get("backend_used", ""))
        stats.update(extra)
        return post_md, stats

    if backend == "markpdfdown":
        md_text, stats = run_markpdfdown_now()
        post_md, extra = _postprocess(md_text or "", stats.get("stderr", ""), stats.get("backend_used", ""))
        stats.update(extra)
        return post_md, stats

    # auto
    md_text, stats = run_markitdown_first()
    if md_text is not None:
        post_md, extra = _postprocess(md_text, stats.get("stderr", ""), stats.get("backend_used", ""))
        stats.update(extra)
        return post_md, stats
    # fallback
    md_text2, stats2 = run_markpdfdown_now()
    post_md2, extra2 = _postprocess(md_text2 or "", stats2.get("stderr", ""), stats2.get("backend_used", ""))
    stats2.update(extra2)
    return post_md2, stats2


