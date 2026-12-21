from __future__ import annotations

import json
import hashlib
import re
import sys
from collections import OrderedDict
from pathlib import Path

import pypdfium2 as pdfium
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "Grade 11 Maths"  # Contains the supplied NSC (Grade 12) topic extracts.
P1 = ROOT / "zuhayr maths+phys" / "MATH P1 Q and MEMOS"
P2 = ROOT / "zuhayr maths+phys" / "MATH P2 Q and MEMOS"
PHYS = ROOT / "zuhayr maths+phys" / "PHYS Q and MEMOS"
CHEM = ROOT / "zuhayr maths+phys" / "CHEM Q and MEMOS"
BIO = ROOT / "Grade 11 Maths" / "Grade 12 Bio"
OUTPUT = ROOT / "assets" / "topic-practice"

TOPICS = [
    {"id": "functions", "title": "Functions & Graphs", "subject": "maths", "section": "Paper 1", "paper": 1, "sources": [(LEGACY / "Functions & Graphs Questions.pdf", LEGACY / "Functions & Graphs Memo.pdf")]},
    {"id": "calculus", "title": "Differential Calculus", "subject": "maths", "section": "Paper 1", "paper": 1, "sources": [(LEGACY / "Determining the Derivative of an Expression Questions.pdf", LEGACY / "Determining the Derivative of an Expression QNM.pdf"), (LEGACY / "Applications of Calculus Questions.pdf", LEGACY / "Applications of Calculus Memo.pdf")]},
    {"id": "algebra", "title": "Algebra, Equations & Inequalities", "subject": "maths", "section": "Paper 1", "paper": 1, "sources": [(LEGACY / "Exponents & Surds Questions.pdf", LEGACY / "Exp+surds QNM.pdf"), (LEGACY / "Equations & Inequalities Questions.pdf", LEGACY / "Equations & Inequalities QNM.pdf")]},
    {"id": "patterns", "title": "Patterns, Sequences & Series", "subject": "maths", "section": "Paper 1", "paper": 1, "sources": [(P1 / "Number Patterns Questions.pdf", LEGACY / "Number Patterns QNM.pdf")]},
    {"id": "finance", "title": "Finance, Growth & Decay", "subject": "maths", "section": "Paper 1", "paper": 1, "sources": [(LEGACY / "Simple & Compound Interest-Growth & Decay Questions.pdf", LEGACY / "Simple & Compound Interest_Growth & Decay QNM.pdf")]},
    {"id": "probability", "title": "Probability & Counting Principle", "subject": "maths", "section": "Paper 1", "paper": 1, "sources": [(LEGACY / "Probability Terminology Questions.pdf", LEGACY / "Probability Terminology QNM.pdf"), (LEGACY / "Calculating Probability Questions.pdf", LEGACY / "Calculating Probability QNM.pdf"), (LEGACY / "The Counting Principle Questions.pdf", LEGACY / "The Counting Principle QNM.pdf")]},
    {"id": "trigonometry", "title": "Trigonometry", "subject": "maths", "section": "Paper 2", "paper": 2, "sources": [(LEGACY / "Trigonometric Graphs Questions.pdf", LEGACY / "Trigonometric Graphs QNM.pdf"), (LEGACY / "Trigonometric Identities & Equations Questions.pdf", LEGACY / "Trigonometric Identities & Equations Memo.pdf"), (LEGACY / "Solution of Triangles Questions.pdf", LEGACY / "Solution of Triangles QNM.pdf")]},
    {"id": "analytical-geometry", "title": "Analytical Geometry", "subject": "maths", "section": "Paper 2", "paper": 2, "sources": [(LEGACY / "Analytical Geometry of Straight Lines Questions.pdf", LEGACY / "Analytical Geometry of Straight Lines Memo.pdf"), (LEGACY / "Analytical Geometry of Circles Questions.pdf", LEGACY / "Analytical Geometry of Circles  Memo.pdf")]},
    {"id": "euclidean-geometry", "title": "Euclidean Geometry", "subject": "maths", "section": "Paper 2", "paper": 2, "sources": [(LEGACY / "Euclidean Geometry of Circles Questions.pdf", LEGACY / "Euclidean Geometry of Circles Memo.pdf"), (LEGACY / "Similar Triangles Questions.pdf", LEGACY / "Similar Triangles QNM.pdf"), (LEGACY / "The Proportional Division Theorem Questions.pdf", LEGACY / "The Proportional Division Theorem Memo.pdf")]},
    {"id": "statistics", "title": "Statistics & Regression", "subject": "maths", "section": "Paper 2", "paper": 2, "sources": [(LEGACY / "Measures of Central Tendency Questions.pdf", LEGACY / "Measures of Central Tendency QNM.pdf"), (LEGACY / "Measures of Spread Questions.pdf", LEGACY / "Measures of Spread QNM.pdf"), (LEGACY / "Bivariate Data & Regression Questions.pdf", LEGACY / "Bivariate Data & Regression QNM.pdf")]},
]

TOPICS.extend([
    {"id": "definitions", "title": "Definitions", "subject": "physical-sciences", "section": "Definitions", "paper": 0, "mixedSources": True, "sources": [(ROOT / "sources" / "Definitions Questions with memos.pdf", ROOT / "sources" / "Definitions Questions with memos.pdf")]},
    {"id": "newtons-laws", "title": "Q2 - Newton's Laws", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q2 - Newton's Laws Questions.pdf", PHYS / "Q2 - Newton's Laws Questions with memos.pdf")]},
    {"id": "vertical-projectile-motion", "title": "Q3 - Vertical Projectile Motion", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q3 - Vertical Projectile Motion Questions.pdf", PHYS / "Q3 - Vertical Projectile Motion Questions with memos.pdf")]},
    {"id": "momentum-impulse", "title": "Q4 - Momentum & Impulse", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q4 - Momentum & Impulse Questions.pdf", PHYS / "Q4 - Momentum & Impulse Questions with memos.pdf")]},
    {"id": "work-energy-power", "title": "Q5 - Work, Energy & Power", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q5 - Work, Energy & Power Questions.pdf", PHYS / "Q5 - Work, Energy & Power Questions with memos.pdf")]},
    {"id": "doppler-effect", "title": "Q6 - Doppler Effect", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q6 - Doppler Effect Questions.pdf", PHYS / "Q6 - Doppler Effect Questions with memos.pdf")]},
    {"id": "electrostatics", "title": "Q7 - Electrostatics", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q7 - Electrostatics Questions.pdf", PHYS / "Q7 - Electrostatics Questions with memos.pdf")]},
    {"id": "electric-circuits", "title": "Q8 - Electric Circuits", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q8 - Electric Circuits Questions.pdf", PHYS / "Q8 - Electric Circuits Questions with memos.pdf")]},
    {"id": "electrodynamics", "title": "Q9 - Electrodynamics", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q9 - Electrodynamics Questions.pdf", PHYS / "Q9 - Electrodynamics Questions with memos.pdf")]},
    {"id": "emission-absorption-spectra", "title": "Q10 - Emission & Absorption Spectra", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q10 - Emission & Absorption Spectra Questions.pdf", PHYS / "Q10 - Emission & Absorption Spectra Questions with memos.pdf")]},
    {"id": "photoelectric-effect", "title": "Q10 - Photoelectric Effect", "subject": "physical-sciences", "section": "Paper 1 - Physics", "paper": 1, "sources": [(PHYS / "Q10 - Photoelectric Effect Questions.pdf", PHYS / "Q10 - Photoelectric Effect Questions with memos.pdf")]},
    {"id": "organic-molecules", "title": "Q2 - Organic Chemistry - Molecules", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q2 - Organic Chemistry - Molecules Questions.pdf", CHEM / "Q2 - Organic Chemistry - Molecules Questions with memos.pdf")]},
    {"id": "organic-intermolecular-forces", "title": "Q3 - Organic Chemistry - Intermolecular Forces", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q3 - Organic Chemistry - Intermolecular Forces Questions.pdf", CHEM / "Q3 - Organic Chemistry - Intermolecular Forces Questions with me.pdf")]},
    {"id": "organic-reactions", "title": "Q4 - Organic Chemistry - Reactions", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q4 - Organic Chemistry - Reactions Questions.pdf", CHEM / "Q4 - Organic Chemistry - Reactions Questions with memos.pdf")]},
    {"id": "energy-change", "title": "Q5 - Energy & Change", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q5 - Energy & Change Questions.pdf", CHEM / "Q5 - Energy & Change Questions with memos.pdf")]},
    {"id": "rates-of-reaction", "title": "Q5 - Rates of Reaction", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q5 - Rates of Reaction Questions.pdf", CHEM / "Q5 - Rates of Reaction Questions with memos.pdf")]},
    {"id": "equilibrium", "title": "Q6 - Equilibrium", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q6 - Equilibrium Questions.pdf", CHEM / "Q6 - Equilibrium Questions with memos.pdf")]},
    {"id": "acids-bases", "title": "Q7 - Acids & Bases", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q7 - Acids & Bases Questions.pdf", CHEM / "Q7 - Acids & Bases Questions with memos.pdf")]},
    {"id": "electrochemical-galvanic", "title": "Q8 - Electrochemical Cells - Galvanic", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q8 - Electrochemical Cells - Galvanic Questions.pdf", CHEM / "Q8 - Electrochemical Cells - Galvanic Questions with memos.pdf")]},
    {"id": "electrochemical-electrolytic", "title": "Q9 - Electrochemical Cells - Electrolytic", "subject": "physical-sciences", "section": "Paper 2 - Chemistry", "paper": 2, "sources": [(CHEM / "Q9 - Electrochemical Cells - Electrolytic Questions.pdf", CHEM / "Q9 - Electrochemical Cells - Electrolytic Questions with memos.pdf")]},
    {"id": "dna-rna", "title": "DNA & RNA", "subject": "life-sciences", "section": "DNA: The code of Life", "paper": 0, "sources": [(BIO / "DNA & RNA Questions.pdf", BIO / "DNA & RNA Questions with memos.pdf")]},
    {"id": "protein-synthesis", "title": "Protein Synthesis", "subject": "life-sciences", "section": "DNA: The code of Life", "paper": 0, "sources": [(BIO / "Protein Synthesis Questions.pdf", BIO / "Protein Synthesis Questions with memos.pdf")]},
    {"id": "endocrine-system", "title": "Endocrine System", "subject": "life-sciences", "section": "Endocrine System", "paper": 0, "sources": [(BIO / "Endocrine System Questions.pdf", BIO / "Endocrine System Questions with memos.pdf")]},
    {"id": "evolution-present-times", "title": "Evolution in Present Times", "subject": "life-sciences", "section": "Evolution", "paper": 0, "sources": [(BIO / "Evolution in Present Times Questions.pdf", BIO / "Evolution in Present Times Questions with memos.pdf")]},
    {"id": "general-evolution", "title": "General Evolution", "subject": "life-sciences", "section": "Evolution", "paper": 0, "sources": [(BIO / "General Evolution Questions.pdf", BIO / "General Evolution Questions with memos.pdf")]},
    {"id": "human-evolution", "title": "Human Evolution", "subject": "life-sciences", "section": "Evolution", "paper": 0, "sources": [(BIO / "Human Evolution Questions.pdf", BIO / "Human Evolution Questions with memos.pdf")]},
    {"id": "lamarckism-darwinism-punctuated-equilibrium", "title": "Lamarckism, Darwinism, Punctuated Equilibrium", "subject": "life-sciences", "section": "Evolution", "paper": 0, "sources": [(BIO / "Lamarckism, Darwinism, Punctuated Equilibrium Questions.pdf", BIO / "Lamarckism, Darwinism, Punctuated Equilibrium Questions with mem.pdf")]},
    {"id": "speciation", "title": "Speciation", "subject": "life-sciences", "section": "Evolution", "paper": 0, "sources": [(BIO / "Speciation Questions.pdf", BIO / "Speciation Questions with memos.pdf")]},
    {"id": "concepts-in-inheritance", "title": "Concepts in Inheritance", "subject": "life-sciences", "section": "Genetics and Inheritance", "paper": 0, "sources": [(BIO / "Concepts in Inheritance Questions.pdf", BIO / "Concepts in Inheritance Questions with memos.pdf")]},
    {"id": "genetic-engineering", "title": "Genetic Engineering", "subject": "life-sciences", "section": "Genetics and Inheritance", "paper": 0, "sources": [(BIO / "Genetic Engineering Questions.pdf", BIO / "Genetic Engineering Questions with memos.pdf")]},
    {"id": "genetic-lineages", "title": "Genetic Lineages/Pedigrees, Paternity Testing and Genetic Links", "subject": "life-sciences", "section": "Genetics and Inheritance", "paper": 0, "sources": [(BIO / "Genetic Lineages-Pedigrees, Paternity Testing and Genetic Links .pdf", BIO / "Genetic Lineages-Pedigrees, Paternity Testing and Genetic Links  (1).pdf")]},
    {"id": "monohybrid-dihybrid-crosses", "title": "Monohybrid and Dihybrid Crosses", "subject": "life-sciences", "section": "Genetics and Inheritance", "paper": 0, "sources": [(BIO / "Monohybrid and Dihybrid Crosses Questions.pdf", BIO / "Monohybrid and Dihybrid Crosses Questions with memos.pdf")]},
    {"id": "mutations", "title": "Mutations", "subject": "life-sciences", "section": "Genetics and Inheritance", "paper": 0, "sources": [(BIO / "Mutations Questions.pdf", BIO / "Mutations Questions with memos.pdf")]},
    {"id": "sex-determination-inheritance", "title": "Sex Determination, Sex-linked Inheritance and Blood Grouping", "subject": "life-sciences", "section": "Genetics and Inheritance", "paper": 0, "sources": [(BIO / "Sex Determination, Sex-linked Inheritance and Blood Grouping Que.pdf", BIO / "Sex Determination, Sex-linked Inheritance and Blood Grouping Que (1).pdf")]},
    {"id": "homeostasis", "title": "Homeostasis", "subject": "life-sciences", "section": "Homeostasis", "paper": 0, "sources": [(BIO / "Homeostasis Questions.pdf", BIO / "Homeostasis Questions with memos.pdf")]},
    {"id": "female-reproductive-system", "title": "Female - Reproductive System Structure", "subject": "life-sciences", "section": "Human Reproduction", "paper": 0, "sources": [(BIO / "Female - Reproductive System Structure Questions.pdf", BIO / "Female - Reproductive System Structure Questions with memos.pdf")]},
    {"id": "male-reproductive-system", "title": "Male - Reproductive System Structure", "subject": "life-sciences", "section": "Human Reproduction", "paper": 0, "sources": [(BIO / "Male - Reproductive System Structure Questions.pdf", BIO / "Male - Reproductive System Structure Questions with memos.pdf")]},
    {"id": "menstrual-cycle-fertilisation-pregnancy", "title": "Menstrual Cycle, Fertilisation, Pregnancy", "subject": "life-sciences", "section": "Human Reproduction", "paper": 0, "sources": [(BIO / "Menstrual Cycle, Fertilisation, Pregnancy Questions.pdf", BIO / "Menstrual Cycle, Fertilisation, Pregnancy Questions with memos.pdf")]},
    {"id": "meiosis-abnormal-meiosis", "title": "Meiosis & Abnormal Meiosis", "subject": "life-sciences", "section": "Human Reproduction", "paper": 0, "sources": [(BIO / "Meiosis & Abnormal Meiosis Questions.pdf", BIO / "Meiosis & Abnormal Meiosis Questions with memos.pdf")]},
    {"id": "plant-hormones", "title": "Plant Hormones", "subject": "life-sciences", "section": "Human Reproduction", "paper": 0, "sources": [(BIO / "Plant Hormones Questions.pdf", BIO / "Plant Hormones Questions with memos.pdf")]},
    {"id": "human-ear", "title": "Human Ear", "subject": "life-sciences", "section": "Responding to the Environment (Humans)", "paper": 0, "sources": [(BIO / "Human Ear Questions.pdf", BIO / "Human Ear Questions with memos.pdf")]},
    {"id": "human-eye", "title": "Human Eye", "subject": "life-sciences", "section": "Responding to the Environment (Humans)", "paper": 0, "sources": [(BIO / "Human Eye Questions.pdf", BIO / "Human Eye Questions with memos.pdf")]},
    {"id": "nervous-system", "title": "Nervous System - Central/Peripheral/Autonomic", "subject": "life-sciences", "section": "Responding to the Environment (Humans)", "paper": 0, "sources": [(BIO / "Nervous System - Central-Peripheral-Autonomic Questions.pdf", BIO / "Nervous System - Central-Peripheral-Autonomic Questions with mem.pdf")]},
    {"id": "scientific-method", "title": "Scientific Method", "subject": "life-sciences", "section": "Responding to the Environment (Humans)", "paper": 0, "sources": [(BIO / "Scientific Method Questions.pdf", BIO / "Scientific Method Questions with memos.pdf")]},
    {"id": "vertebrate-reproductive-strategies", "title": "Vertebrate Reproductive Strategies", "subject": "life-sciences", "section": "Responding to the Environment (Humans)", "paper": 0, "sources": [(BIO / "Vertebrate Reproductive Strategies Questions.pdf", BIO / "Vertebrate Reproductive Strategies Questions with memos.pdf")]},
])

TITLE_RE = re.compile(r"20\d{2}\s*-\s*(?:November|May/June)\s*-\s*Paper\s+[12]\s*-\s*Question\s+\d+[^\r\n]*", re.I)
PAGE_METADATA = {}


def pdfium_char_index(text: str, python_index: int) -> int:
    """PDFium indexes UTF-16 code units; Python indexes Unicode code points."""
    return len(text[:python_index].encode("utf-16-le")) // 2


def stable_question_id(subject: str, paper: int, title: str) -> tuple[str, str, str]:
    match = re.search(r"(?P<year>20\d{2})\s*-\s*(?P<session>November|May/June)\s*-\s*Paper\s+(?P<paper>[12])\s*-\s*Question\s+(?P<qid>\d+)(?P<part>\s*-\s*Part\s+[^\r\n]+)?", title, re.I)
    if not match:
        digest = hashlib.sha256(f"{subject}|{paper}|{title}".casefold().encode()).hexdigest()[:16]
        return f"q-{digest}", "unparsed", title
    exam_id = f"{match['year']}-{match['session'].lower().replace('/', '-')}-p{match['paper']}"
    question_ref = f"Q{match['qid']}" + re.sub(r"\s+", "", match['part'] or "")
    slug = re.sub(r"[^a-z0-9]+", "-", f"{subject}-{exam_id}-{question_ref.lower()}").strip("-")
    return f"q-{slug}", exam_id, question_ref


def page_refs(paths: list[str]) -> list[dict]:
    return [{"path": path, **PAGE_METADATA.get(path, {})} for path in paths]


def heading_records(page, memo: bool | None):
    text_page = page.get_textpage()
    text = text_page.get_text_range()
    records = []
    for match in TITLE_RE.finditer(text):
        raw = " ".join(match.group().split()).strip()
        has_memo = re.search(r"\bMemo\s*$", raw, re.I) is not None
        if memo is not None and memo != has_memo:
            continue
        title = re.sub(r"\s*Memo\s*$", "", raw, flags=re.I).strip()
        first = text_page.get_charbox(pdfium_char_index(text, match.start()))
        last = text_page.get_charbox(pdfium_char_index(text, match.end() - 1))
        records.append({"title": title, "memo": has_memo, "top": max(first[3], last[3]), "bottom": min(first[1], last[1])})
    return sorted(records, key=lambda item: item["top"], reverse=True)


def separator_rows(image: Image.Image):
    pixels = np.asarray(image.convert("RGB"), dtype=np.int16)
    red, green, blue = pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]
    is_green = (green >= 105) & ((green - red) >= 24) & ((green - blue) >= 18)
    coverage = is_green.mean(axis=1)
    candidates = np.flatnonzero((coverage >= 0.55) & (np.arange(image.height) >= image.height * 0.5))
    groups = []
    for row in candidates:
        if not groups or row > groups[-1][-1] + 1:
            groups.append([int(row)])
        else:
            groups[-1].append(int(row))
    return [(group[0], group[-1], float(coverage[group].max())) for group in groups if len(group) <= 12]


def trim_outer_whitespace(image: Image.Image, padding: int = 22) -> Image.Image:
    """Remove blank page margins while preserving a small breathing edge."""
    rgb = np.asarray(image.convert("RGB"))
    darkest = rgb.min(axis=2)
    chroma = rgb.max(axis=2).astype(np.int16) - darkest.astype(np.int16)
    ink = (darkest < 233) | ((chroma > 30) & (darkest < 250))
    row_counts = ink.sum(axis=1)
    row_threshold = max(7, round(image.width * 0.001))
    active_rows = np.flatnonzero(row_counts >= row_threshold)
    if not len(active_rows):
        return image
    top, bottom = int(active_rows[0]), int(active_rows[-1]) + 1
    active = ink[top:bottom]
    col_threshold = max(4, round((bottom - top) * 0.0008))
    active_cols = np.flatnonzero(active.sum(axis=0) >= col_threshold)
    if not len(active_cols):
        return image
    left, right = int(active_cols[0]), int(active_cols[-1]) + 1
    box = (max(0, left - padding), max(0, top - padding), min(image.width, right + padding), min(image.height, bottom + padding))
    if box == (0, 0, image.width, image.height):
        return image
    return image.crop(box)


def render_region(page, y_top, y_bottom, dest: Path, memo: bool = False):
    width, height = page.get_size()
    # Question sheets need enough pixels for crisp text and formulae on modern
    # high-density displays. Keep memo rendering at its established scale so
    # this quality pass does not alter any memo page boundaries.
    scale = 2.0 if memo else 3.0
    rendered = page.render(scale=scale, rotation=page.get_rotation()).to_pil().convert("RGB")
    top = max(0, round((height - min(height, y_top)) * scale))
    bottom = min(rendered.height, round((height - max(0, y_bottom)) * scale))
    if bottom <= top:
        return False
    crop = rendered.crop((0, top, rendered.width, bottom))

    # End memo images at the original green separator when the crop contains it.
    if memo:
        separators = separator_rows(crop)
        if separators:
            separator_top, separator_bottom, _ = separators[-1]
            content_above_separator = np.asarray(crop.crop((0, 0, crop.width, separator_top)).convert("RGB"), dtype=np.int16)
            if content_above_separator.size:
                red, green, blue = content_above_separator[:, :, 0], content_above_separator[:, :, 1], content_above_separator[:, :, 2]
                green_ink = (green - red >= 24) & (green - blue >= 18)
                has_real_content = np.any((content_above_separator.min(axis=2) < 215) & ~green_ink)
            else:
                has_real_content = False
            if not has_real_content:
                return False
            crop = crop.crop((0, 0, crop.width, min(crop.height, separator_bottom + 4)))

    crop = trim_outer_whitespace(crop)

    # Recolor blue title bands and selected blue source markup to sage green.
    pixels = np.asarray(crop.convert("RGB"))
    hsv = np.asarray(crop.convert("HSV")).copy()
    hue, saturation = hsv[:, :, 0], hsv[:, :, 1]
    blue = (hue >= 118) & (hue <= 151) & (saturation >= 24)
    hsv[:, :, 0][blue] = 77
    hsv[:, :, 1][blue] = np.minimum(saturation[blue].astype(np.float32) * 1.4, 115).astype(np.uint8)
    crop = Image.fromarray(hsv, mode="HSV").convert("RGB")
    if memo:
        final_pixels = np.asarray(crop, dtype=np.int16)
        red, green, blue = final_pixels[:, :, 0], final_pixels[:, :, 1], final_pixels[:, :, 2]
        green_ink = (green - red >= 24) & (green - blue >= 18)
        if not np.any((final_pixels.min(axis=2) < 215) & ~green_ink):
            return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    if memo:
        crop.save(dest, "JPEG", quality=88, optimize=True)
    else:
        # Disable chroma subsampling so thin coloured lines and small symbols
        # stay sharp alongside the higher-resolution text.
        crop.save(dest, "JPEG", quality=95, subsampling=0, optimize=True)
    return True


def extract_sections(pdf_path: Path, memo: bool, output_dir: Path, mixed: bool = False):
    doc = pdfium.PdfDocument(str(pdf_path))
    sections = OrderedDict()
    active = None
    image_index = 0
    for page_number in range(len(doc)):
        page = doc[page_number]
        width, height = page.get_size()
        # Use both question and memo headings as boundaries. Otherwise a question
        # page between two memo pages can be absorbed into the active memo crop.
        records = heading_records(page, None)
        source_id = pdf_path.resolve().relative_to(ROOT).as_posix()
        box = list(page.get_bbox())
        media_box = list(page.get_mediabox())
        crop_box = list(page.get_cropbox())
        rotation = page.get_rotation()
        if not records:
            if active:
                image_index += 1
                path = output_dir / f"{image_index:04d}-{page_number + 1:03d}.jpg"
                if render_region(page, height, 0, path, memo=memo):
                    relative = path.relative_to(ROOT).as_posix()
                    sections[active]["pages"].append(relative)
                    PAGE_METADATA[relative] = {"sourceDocumentId": source_id, "sourcePage": page_number + 1, "pageBox": box, "mediaBox": media_box, "cropBox": crop_box, "rotation": rotation, "cropBounds": box}
            continue

        # The region before a new, different question heading can finish the
        # previous section. A repeated heading for the same question marks a
        # duplicate scan, so do not append its question content to the memo.
        if active and records[0]["title"].casefold() != active.casefold():
            first_y = records[0]["top"]
            # Ignore only the page's top furniture band; a continuation begins
            # lower on the source page and must have real page area before the
            # next section heading.
            if first_y < height * 0.9:
                image_index += 1
                path = output_dir / f"{image_index:04d}-{page_number + 1:03d}-cont.jpg"
                if render_region(page, height, first_y, path, memo=memo):
                    relative = path.relative_to(ROOT).as_posix()
                    sections[active]["pages"].append(relative)
                    PAGE_METADATA[relative] = {"sourceDocumentId": source_id, "sourcePage": page_number + 1, "pageBox": box, "mediaBox": media_box, "cropBox": crop_box, "rotation": rotation, "cropBounds": [0, first_y, width, height]}

        for idx, record in enumerate(records):
            if record["memo"] != memo:
                active = None
                continue
            key = record["title"]
            if key not in sections:
                sections[key] = {"title": key, "pages": []}
            active = key
            next_y = records[idx + 1]["top"] if idx + 1 < len(records) else 0
            image_index += 1
            path = output_dir / f"{image_index:04d}-{page_number + 1:03d}.jpg"
            if render_region(page, record["top"], next_y, path, memo=memo):
                relative = path.relative_to(ROOT).as_posix()
                sections[key]["pages"].append(relative)
                PAGE_METADATA[relative] = {"sourceDocumentId": source_id, "sourcePage": page_number + 1, "pageBox": box, "mediaBox": media_box, "cropBox": crop_box, "cropBounds": [0, next_y, width, record["top"]]}
    return sections


PAGE_HASHES = {}


def append_unique_pages(target: list[str], incoming: list[str]):
    seen = set()
    for page in target:
        if page not in PAGE_HASHES:
            PAGE_HASHES[page] = hashlib.sha256((ROOT / page).read_bytes()).hexdigest()
        seen.add(PAGE_HASHES[page])
    for page in incoming:
        if page not in PAGE_HASHES:
            PAGE_HASHES[page] = hashlib.sha256((ROOT / page).read_bytes()).hexdigest()
        digest = PAGE_HASHES[page]
        if digest not in seen:
            target.append(page)
            seen.add(digest)


def content_after_green_end(image_path: str):
    with Image.open(ROOT / image_path) as image:
        separators = separator_rows(image)
        if not separators:
            return False
        _, separator_bottom, _ = separators[-1]
        pixels = np.asarray(image.convert("RGB"))[separator_bottom + 1:]
        if not pixels.size:
            return False
        ink = (pixels.min(axis=2) < 239) | (pixels.max(axis=2) - pixels.min(axis=2) > 22)
        row_ink = ink.sum(axis=1)
        return bool((row_ink >= max(4, round(image.width * 0.005))).any())


def main():
    data_path = ROOT / "topic-data.js"
    existing_data = {}
    if data_path.exists():
        payload = re.search(r"window\.TOPIC_DATA\s*=\s*(\[.*\]);", data_path.read_text(encoding="utf-8"), re.S)
        if payload:
            existing_data = {item["id"]: item for item in json.loads(payload.group(1))}
    report_path = ROOT / "topic-build-report.json"
    existing_report = {item["id"]: item for item in json.loads(report_path.read_text(encoding="utf-8"))} if report_path.exists() else {}
    args = sys.argv[1:]
    questions_only = "--questions-only" in args
    only = set(args) - {"--questions-only"}
    if questions_only:
        for topic in TOPICS:
            if only and topic["id"] not in only:
                continue
            refreshed = 0
            for pair_index, (question_pdf, _memo_pdf) in enumerate(topic["sources"], 1):
                if not question_pdf.exists():
                    raise FileNotFoundError(question_pdf)
                base = OUTPUT / topic["id"] / f"source-{pair_index}"
                sections = extract_sections(question_pdf, False, base / "questions", topic.get("mixedSources", False))
                refreshed += sum(len(item["pages"]) for item in sections.values())
            print(f"{topic['id']}: refreshed {refreshed} question page crops at high resolution")
        if not only or "annuities" in only:
            annuity_pdf = LEGACY / "Annuities Questions.pdf"
            if not annuity_pdf.exists():
                raise FileNotFoundError(annuity_pdf)
            annuity_sections = extract_sections(annuity_pdf, False, OUTPUT / "annuities" / "source-1" / "questions")
            annuity_data = [{"title": item["title"], "pages": item["pages"]} for item in annuity_sections.values()]
            (ROOT / "annuities-question-data.js").write_text(
                "window.ANNUITIES_QUESTION_DATA = " + json.dumps(annuity_data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                encoding="utf-8",
            )
            print(f"annuities: refreshed {sum(len(item['pages']) for item in annuity_data)} question page crops at high resolution")
        return
    report = []
    for topic in TOPICS:
        if only and topic["id"] not in only:
            continue
        all_questions = OrderedDict()
        all_memos = OrderedDict()
        for pair_index, (question_pdf, memo_pdf) in enumerate(topic["sources"], 1):
            for source in (question_pdf, memo_pdf):
                if not source.exists():
                    raise FileNotFoundError(source)
            base = OUTPUT / topic["id"] / f"source-{pair_index}"
            mixed = topic.get("mixedSources", False)
            q = extract_sections(question_pdf, False, base / "questions", mixed)
            m = extract_sections(memo_pdf, True, base / "memos", mixed)
            for key, value in q.items():
                append_unique_pages(all_questions.setdefault(key, {"title": key, "pages": []})["pages"], value["pages"])
            for key, value in m.items():
                append_unique_pages(all_memos.setdefault(key, {"title": key, "pages": []})["pages"], value["pages"])
        question_items = []
        missing_memos = []
        memo_only = []
        review_queue = []
        used_memos = set()
        for key, question in all_questions.items():
            memo = all_memos.get(key)
            stable_id, exam_id, question_ref = stable_question_id(topic.get("subject", "maths"), topic["paper"], key)
            if memo and memo["pages"]:
                question_items.append({"id": stable_id, "examId": exam_id, "questionId": question_ref, "title": key, "questionPages": question["pages"], "memoPages": memo["pages"], "questionPageRefs": page_refs(question["pages"]), "memoPageRefs": page_refs(memo["pages"]), "memoId": f"{stable_id}-memo", "associationStatus": "matched", "associationMethod": "exact-source-heading"})
                used_memos.add(key)
            else:
                missing_memos.append(key)
                question_items.append({"id": stable_id, "examId": exam_id, "questionId": question_ref, "title": key, "questionPages": question["pages"], "memoPages": [], "questionPageRefs": page_refs(question["pages"]), "memoPageRefs": [], "memoId": f"{stable_id}-memo", "associationStatus": "unresolved", "associationMethod": None})
                review_queue.append({"examId": exam_id, "subject": topic.get("subject", "maths"), "paper": topic["paper"], "questionId": question_ref, "questionTitle": key, "reason": "No exact memo heading in configured source documents", "sourcePages": page_refs(question["pages"])})
        memo_only = [key for key in all_memos if key not in used_memos]
        for key in memo_only:
            memo_question_id, memo_exam_id, memo_question_ref = stable_question_id(topic.get("subject", "maths"), topic["paper"], key)
            review_queue.append({"examId": memo_exam_id, "subject": topic.get("subject", "maths"), "paper": topic["paper"], "questionId": memo_question_ref, "memoId": f"{memo_question_id}-memo", "memoTitle": key, "reason": "Memo heading has no exact question heading", "sourcePages": page_refs(all_memos[key]["pages"])})
        topic_record = {"schemaVersion": 2, "id": topic["id"], "title": topic["title"], "subject": topic.get("subject", "maths"), "section": topic.get("section", f"Paper {topic['paper']}" if topic["paper"] else "Topic"), "paper": topic["paper"], "questions": question_items, "reviewQueue": review_queue}
        existing_data[topic["id"]] = topic_record
        final_memo_pages = [item["memoPages"][-1] for item in question_items if item.get("memoPages")]
        trailing_after_green_end = [path for path in final_memo_pages if content_after_green_end(path)]
        report.append({"id": topic["id"], "questionCount": len(all_questions), "memoCount": len(all_memos), "matched": len(all_questions) - len(missing_memos), "missingMemos": missing_memos, "memoOnly": memo_only, "reviewQueueCount": len(review_queue), "finalMemoPagesChecked": len(final_memo_pages), "finalMemoPagesWithContentAfterGreenEnd": trailing_after_green_end})

        existing_report[topic["id"]] = report[-1]
    for topic in TOPICS:
        record = existing_data.get(topic["id"])
        if record:
            record["subject"] = topic.get("subject", "maths")
            record["section"] = topic.get("section", f"Paper {topic['paper']}" if topic["paper"] else "Topic")
    ordered_data = [existing_data[item["id"]] for item in TOPICS if item["id"] in existing_data]
    (ROOT / "topic-data.js").write_text("window.TOPIC_DATA = " + json.dumps(ordered_data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    ordered_report = [existing_report[item["id"]] for item in TOPICS if item["id"] in existing_report]
    report_path.write_text(json.dumps(ordered_report, ensure_ascii=False, indent=2), encoding="utf-8")
    for item in report:
        print(f"{item['id']}: {item['matched']}/{item['questionCount']} exact matches; {len(item['missingMemos'])} unresolved questions; {len(item['memoOnly'])} orphan memos; {len(item['finalMemoPagesWithContentAfterGreenEnd'])} pages continue past green end")
        if item["missingMemos"]:
            print("  missing:", " | ".join(item["missingMemos"][:5]))


if __name__ == "__main__":
    main()
