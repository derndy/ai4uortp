#!/usr/bin/env python3
"""Extract emission peak and quantum yield data from PDF literature using PyMuPDF + regex."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from typing import Iterable

import fitz  # PyMuPDF


EMISSION_PATTERNS = [
    re.compile(r"(?:emission\s*(?:peak|max(?:imum)?)|\bPL\b\s*(?:peak|max(?:imum)?)|发光峰(?:值)?|最大发射波长)\s*[:：]?\s*(\d{3,4}(?:\.\d+)?)\s*nm", re.IGNORECASE),
    re.compile(r"(?:at|@)\s*(\d{3,4}(?:\.\d+)?)\s*nm", re.IGNORECASE),
]

QY_PATTERNS = [
    re.compile(r"(?:quantum\s*yield|\bQY\b|\bPLQY\b|量子产率)\s*[:：]?\s*(\d{1,3}(?:\.\d+)?)\s*%", re.IGNORECASE),
    re.compile(r"(?:quantum\s*yield|\bQY\b|\bPLQY\b|量子产率)\s*[:：]?\s*(0(?:\.\d+)?)\b", re.IGNORECASE),
]


def extract_text(pdf_path: Path) -> str:
    text_chunks: list[str] = []
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text_chunks.append(page.get_text("text"))
    return "\n".join(text_chunks)


def unique_preserve_order(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            out.append(value)
    return out


def normalize_qy(matches: list[str]) -> list[str]:
    normalized: list[str] = []
    for m in matches:
        value = float(m)
        if value <= 1.0:
            value *= 100.0
        normalized.append(f"{value:.2f}%")
    return unique_preserve_order(normalized)


def find_all(patterns: list[re.Pattern[str]], text: str) -> list[str]:
    found: list[str] = []
    for pat in patterns:
        found.extend(pat.findall(text))
    return unique_preserve_order(found)


def parse_pdf(pdf_path: Path) -> dict[str, str]:
    text = extract_text(pdf_path)

    emission_nm = [f"{v} nm" for v in find_all(EMISSION_PATTERNS, text)]
    qy = normalize_qy(find_all(QY_PATTERNS, text))

    return {
        "file": pdf_path.name,
        "emission_peaks": "; ".join(emission_nm),
        "quantum_yield": "; ".join(qy),
    }


def run(input_dir: Path, output_csv: Path) -> None:
    pdf_files = sorted(input_dir.glob("*.pdf")) + sorted(input_dir.glob("*.PDF"))
    unique_pdf_paths = [Path(p) for p in unique_preserve_order(str(p) for p in pdf_files)]
    parsed_rows = [parse_pdf(pdf) for pdf in unique_pdf_paths]

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "emission_peaks", "quantum_yield"])
        writer.writeheader()
        writer.writerows(parsed_rows)

    print(f"Processed {len(parsed_rows)} PDF(s). CSV written to: {output_csv}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract emission peaks and quantum yields from PDFs.")
    parser.add_argument("--input-dir", type=Path, default=Path("pdfs"), help="Directory containing PDF files.")
    parser.add_argument("--output", type=Path, default=Path("output/literature_metrics.csv"), help="Output CSV path.")
    args = parser.parse_args()

    run(args.input_dir, args.output)


if __name__ == "__main__":
    main()
