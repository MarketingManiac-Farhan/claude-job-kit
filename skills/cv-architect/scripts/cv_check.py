#!/usr/bin/env python3
"""cv_check.py: deterministic ATS-parseability and quality gate for a finished CV.

Usage:
  python3 cv_check.py <cv.pdf|cv.docx> [--jd job_description.txt] [--market uk|us] [--json]

Exit codes: 0 = pass, 2 = findings (fix and re-run), 1 = bad arguments or could not read the file.

Mirrors what real parsers (Workday, Greenhouse, Taleo, iCIMS) actually do: extract text in
reading order, look for contact details in the body, find standard section headings,
read dates, then match vocabulary against the job description. It does not "score" the
candidate; it finds the structural reasons a good candidate gets parsed badly.

Requirements: Python 3.8+, python-docx (pip install python-docx) for .docx files,
poppler-utils (pdftotext, pdfinfo) for .pdf files.

MIT License. Part of claude-job-kit.
"""
import sys, re, json, subprocess, os, zipfile, shutil, argparse
from collections import Counter

STANDARD_HEADINGS = {
    "summary": ["summary", "professional summary", "profile", "personal statement", "personal profile", "about"],
    "experience": ["experience", "work experience", "professional experience", "employment", "employment history", "career history", "work history"],
    "education": ["education", "qualifications", "education and qualifications", "academic background"],
    "skills": ["skills", "key skills", "technical skills", "core skills", "core competencies", "competencies"],
}
FILLER = ["results-driven", "results driven", "detail-oriented", "detail oriented", "team player", "hard-working", "hardworking",
          "go-getter", "think outside the box", "synergy", "dynamic professional", "proven track record", "responsible for",
          "duties included", "passionate about", "self-starter", "excellent communication skills", "motivated individual",
          "references available on request", "references available upon request", "seasoned professional", "guru", "ninja", "rockstar"]
US_SPELLINGS = ["organize", "organized", "organization", "analyze", "analyzed", "optimize", "optimized", "optimization", "color", "behavior",
                "labor", "favor", "center", "program management", "specialized", "specialize", "prioritize", "prioritized", "utilize",
                "realize", "realized", "recognize", "recognized", "defense", "catalog", "traveled", "modeling", "maximize", "minimize"]
UK_FORBIDDEN = {"date of birth": r"\b(date of birth|d\.o\.b\.|dob)\b", "marital status": r"\bmarital status\b|\b(married|divorced)\b",
                "nationality line": r"\bnationality\s*:", "age": r"\bage\s*:\s*\d{2}\b"}
DATE_PATTERNS = {
    "Month YYYY": r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}\b",
    "MM/YYYY": r"\b\d{1,2}/\d{4}\b",
    "YYYY-MM": r"\b\d{4}-\d{2}\b",
    "DD/MM/YYYY": r"\b\d{1,2}/\d{1,2}/\d{4}\b",
}
STOP = set(("a an and are as at be by for from has have in is it of on or that the this to with your you we our will need needs looking seeking "
           "role ideal candidate must strong ability able experience experienced years team work working join about across into within also who what "
           "responsibilities requirements required including include benefits salary apply application company through proven results "
           "plus well very more other such their they them using use used etc").split())


def run(cmd):
    return subprocess.run(cmd, capture_output=True).stdout.decode("utf-8", "replace")


def extract_pdf(path):
    if not shutil.which("pdftotext"):
        print("pdftotext not found: install poppler-utils (apt install poppler-utils / brew install poppler)")
        sys.exit(1)
    layout = run(["pdftotext", "-layout", path, "-"])
    raw = run(["pdftotext", path, "-"])
    # some exporters (LibreOffice, Word) put the bullet glyph on its own line; rejoin it with its text
    raw = re.sub(r"^[ \t]*([\u2022\uf0b7\uf0a7\u25cf\u25aa\u25e6\u27a2])[ \t]*\n+[ \t]*", r"\1 ", raw, flags=re.M)
    info = run(["pdfinfo", path]) if shutil.which("pdfinfo") else ""
    m = re.search(r"Pages:\s+(\d+)", info)
    ps = re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info)
    paper = paper_name(float(ps.group(1)) / 72 * 25.4, float(ps.group(2)) / 72 * 25.4) if ps else None
    return raw, layout, (int(m.group(1)) if m else None), {"paper": paper}


def paper_name(w_mm, h_mm):
    if abs(w_mm - 210) < 3 and abs(h_mm - 297) < 3: return "A4"
    if abs(w_mm - 215.9) < 3 and abs(h_mm - 279.4) < 3: return "Letter"
    return f"{round(w_mm)}x{round(h_mm)}mm"


def extract_docx(path):
    try:
        import docx
    except ImportError:
        print("python-docx not found: pip install python-docx")
        sys.exit(1)
    d = docx.Document(path)
    body = "\n".join(("\u2022 " if p._p.pPr is not None and p._p.pPr.numPr is not None or p.style.name.startswith("List") else "") + p.text for p in d.paragraphs)
    table_text = "\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)
    header_text = "\n".join(p.text for s in d.sections for p in s.header.paragraphs)
    footer_text = "\n".join(p.text for s in d.sections for p in s.footer.paragraphs)
    meta = {"tables": len(d.tables), "header_text": header_text, "footer_text": footer_text}
    sec = d.sections[0]
    if sec.page_width and sec.page_height:
        meta["paper"] = paper_name(sec.page_width.mm, sec.page_height.mm)
    if sec.left_margin is not None:
        meta["margins_mm"] = round(min(sec.left_margin.mm, sec.right_margin.mm, sec.top_margin.mm, sec.bottom_margin.mm), 1)
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf8", "ignore")
    meta["textboxes"] = xml.count("<w:txbxContent")
    meta["columns"] = bool(re.search(r'<w:cols[^>]+w:num="([2-9])"', xml))
    meta["images"] = xml.count("<w:drawing") + xml.count("<w:pict")
    return body + "\n" + table_text, body, None, meta


def tokens(s):
    out = []
    for w in re.findall(r"[a-z][a-z0-9+#./-]{1,}", s.lower()):
        w = w.strip(".,;:/-")
        if w not in STOP and len(w) > 2:
            out.append(w)
    return out


def find_phone(text):
    for m in re.finditer(r"\+?\d[\d\s().-]{7,}\d", text):
        digits = re.sub(r"\D", "", m.group())
        if len(digits) >= 9 and not re.fullmatch(r"(19|20)\d{2}(19|20)\d{2}", digits):
            return m.group()
    return None


def main():
    ap = argparse.ArgumentParser(description="ATS-parseability and quality gate for a finished CV.")
    ap.add_argument("file", help="CV as .pdf or .docx")
    ap.add_argument("--jd", help="plain-text job description file")
    ap.add_argument("--market", default="uk", choices=["uk", "us"], help="uk (CV) or us (resume); default uk")
    ap.add_argument("--json", action="store_true", help="print JSON")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(0 if e.code == 0 else 1)
    path, market, as_json, jd = a.file, a.market, a.json, None
    if a.jd:
        if not os.path.exists(a.jd):
            print(f"job description file not found: {a.jd}"); sys.exit(1)
        jd = open(a.jd, encoding="utf8", errors="ignore").read()
        if not jd.strip():
            print(f"job description file is empty: {a.jd}"); sys.exit(1)
    if not os.path.exists(path):
        print("file not found"); sys.exit(1)
    ext = path.lower().rsplit(".", 1)[-1]
    if ext == "pdf": text, layout, pages, meta = extract_pdf(path)
    elif ext == "docx":
        try: text, layout, pages, meta = extract_docx(path)
        except Exception as e: print(f"could not read DOCX ({type(e).__name__}); re-save it from Word or Google Docs"); sys.exit(1)
    else: print("unsupported file type: use .pdf or .docx"); sys.exit(1)
    if not text.strip():
        print("[fix] no extractable text: the file is an image or the text is not real text"); sys.exit(2)

    findings, notes = [], []
    low = text.lower()

    # 1. Contact details in extractable body text
    if not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text):
        findings.append("contact: no email found in extractable text (many parsers may miss headers and footers)")
    if not find_phone(text):
        findings.append("contact: no phone number found in extractable text")
    hf = meta.get("header_text", "") + meta.get("footer_text", "")
    if re.search(r"@|\d[\d\s().-]{7,}\d", hf):
        findings.append("contact: contact details live in the DOCX header/footer; move them into the body (Workday may miss headers)")

    # 2. Standard headings
    for key, variants in STANDARD_HEADINGS.items():
        if not any(re.search(rf"^\s*(?:[a-z]+\s+)?{re.escape(v)}(?:\s*(?:&|and|/|,)\s*[a-z ]{{2,30}})?\s*:?\s*$", low, flags=re.M) for v in variants):
            if key == "summary" and market == "us":
                notes.append("no summary heading; optional for a US resume"); continue
            sugg = ["personal statement", "profile", "summary"] if key == "summary" and market == "uk" else variants[:3]
            findings.append(f"headings: no standard '{key}' heading found on its own line (use one of: {', '.join(sugg)})")

    # 3. Structure hazards
    if meta.get("tables"): findings.append(f"structure: {meta['tables']} table(s) in DOCX; tables fragment in Workday/Taleo parsers")
    if meta.get("textboxes"): findings.append(f"structure: {meta['textboxes']} text box(es); text boxes are often skipped entirely")
    if meta.get("columns"): findings.append("structure: multi-column section layout detected; use single column")
    if meta.get("images"): notes.append(f"{meta['images']} image(s)/graphics present; parsers ignore them, ensure nothing essential is only in an image, and no photo for UK/US")
    if ext == "pdf" and layout:
        wide_gap_lines = sum(1 for l in layout.splitlines() if re.search(r"\S {6,}\S.*\S {6,}\S", l))
        if wide_gap_lines > 8: findings.append(f"structure: {wide_gap_lines} lines with multiple wide gaps suggest a two-column layout; reading order may interleave")

    # 4. Dates
    dmy = re.compile(DATE_PATTERNS["DD/MM/YYYY"])
    counts = {k: len(re.findall(p, dmy.sub(" ", text) if k == "MM/YYYY" else text)) for k, p in DATE_PATTERNS.items()}
    used = [k for k, v in counts.items() if v]
    if len(used) > 1: findings.append(f"dates: mixed formats {used}; pick one (Month YYYY recommended) so employment periods parse correctly")
    if counts.get("DD/MM/YYYY"): findings.append("dates: numeric day/month/year dates are ambiguous across UK/US parsers; use Month YYYY")
    if not any(counts.values()):
        if re.search(r"\b(19|20)\d{2}\s*[-\u2013to]+\s*((19|20)\d{2}|present|current)\b", low):
            findings.append("dates: year-only date ranges found; use Month YYYY (e.g. Jan 2021 - Present) so parsers can calculate tenure")
        else:
            findings.append("dates: no employment dates detected")

    # 5. Length
    words = len(text.split())
    if pages: notes.append(f"{pages} page(s), {words} words")
    if market == "uk" and pages and pages > 2: findings.append(f"length: {pages} pages; UK standard is 2 (3 only for senior/technical/academic)")
    if market == "us" and pages and pages > 2: findings.append(f"length: {pages} pages; US expects 1 (2 for 10+ years)")
    if market == "us" and pages == 2: notes.append("2 pages: fine for a US resume only with 10+ years of experience; otherwise cut to 1")
    want = "A4" if market == "uk" else "Letter"
    if meta.get("paper") and meta["paper"] != want:
        findings.append(f"layout: page size is {meta['paper']}; {market.upper()} employers expect {want}")
    if meta.get("margins_mm") is not None and (meta["margins_mm"] < 12 or meta["margins_mm"] > 30):
        notes.append(f"smallest margin is {meta['margins_mm']}mm; around 20mm reads best")

    # 6. Market-specific content rules
    if market == "uk":
        for name, pat in UK_FORBIDDEN.items():
            if re.search(pat, low): findings.append(f"uk: '{name}' present; Equality Act 2010 conventions say leave it off")
        us_hits = sorted({w for w in US_SPELLINGS if re.search(rf"\b{w}\b", low)})
        if us_hits: notes.append(f"possible US spellings {us_hits[:6]}: use British spelling unless it is a proper noun (e.g. World Health Organization)")
        if re.search(r"\bresume\b", low): findings.append("uk: the word 'resume' appears; UK employers say 'CV'")

    # 7. Filler and weak language
    filler_hits = [f for f in FILLER if f in low]
    if filler_hits: findings.append(f"copy: filler phrases {filler_hits[:6]}; replace with specific, evidenced statements")
    BUL = r"^\s*[\u2022\u25cf\u25aa\u25e6\u2023\u2013\uf0b7\uf0a7\-\*\u00b7\u25a0\u27a2o]\s+\S"
    bullets = []
    for l in (layout if ext == "pdf" and layout else text).splitlines():
        if re.match(BUL, l): bullets.append(l.strip())
        elif bullets and l.strip() and ext == "pdf" and ((len(l) - len(l.lstrip())) >= 2 or re.match(r"^\s*[a-z0-9(£$€%]", l)) and not re.match(r"^\s*[A-Z][^.]{0,60}$", l) and bullets[-1][-1:] not in ".!?":
            bullets[-1] += " " + l.strip()
    if bullets:
        with_num = sum(1 for b in bullets if re.search(r"\d", b))
        pct = round(100 * with_num / len(bullets))
        notes.append(f"{len(bullets)} bullets, {pct}% contain a number")
        if pct < 50: findings.append(f"copy: only {pct}% of bullets are quantified; target 60%+ (XYZ formula: accomplished X, measured by Y, by doing Z)")
        long_b = [b for b in bullets if len(b.split()) > 32]
        if long_b: findings.append(f"copy: {len(long_b)} bullet(s) over 32 words; recruiters skim, keep bullets to 1-2 lines")
        weak = [b for b in bullets if re.match(r"^\W*(responsible for|duties included|helped|assisted|worked on|involved in)", b, flags=re.I)]
        if weak: findings.append(f"copy: {len(weak)} bullet(s) open with duty language ('responsible for', 'helped'); open with a strong verb and an outcome")
    else:
        notes.append("no bullet characters detected; if roles use paragraphs, consider 4-6 bullets for recent roles")

    # 8. Job description vocabulary coverage
    if jd:
        jd_tokens = Counter(tokens(jd)); cv_tokens = set(tokens(text))
        key_terms = [w for w, c in jd_tokens.most_common(60) if len(w) > 3][:40]
        missing = [w for w in key_terms if w not in cv_tokens and not re.search(r"\b" + re.escape(w[:-1] if len(w) > 5 else w[:-1] if w.endswith("e") else w), low)]
        covered = len(key_terms) - len(missing)
        pct_cov = round(100 * covered / len(key_terms)) if key_terms else 100
        notes.append(f"JD vocabulary coverage: {covered}/{len(key_terms)} frequent terms present ({pct_cov}%)")
        if missing and pct_cov >= 70: notes.append(f"JD terms not used (fine if untrue for you): {missing[:15]}")
        elif missing: findings.append(f"jd: frequent job-description terms absent from CV: {missing[:15]} (use the employer's exact vocabulary once, in a real sentence, only where true)")

    result = {"file": path, "market": market, "findings": findings, "notes": notes, "status": "pass" if not findings else "findings"}
    if as_json: print(json.dumps(result, indent=2))
    else:
        print(f"\n{path}  [{market.upper()}]")
        for n in notes: print(f"  note: {n}")
        for f in findings: print(f"  [fix] {f}")
        print(f"\n{'PASS: no structural or copy findings' if not findings else f'{len(findings)} finding(s). Fix and re-run.'}")
    sys.exit(0 if not findings else 2)


if __name__ == "__main__":
    main()
