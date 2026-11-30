"""Regression tests for cv_check.py. Run from the repo root: python3 tests/test_cv_check.py

Each test builds a small fictional CV, runs the checker, and asserts what it must report.
The PDF test needs LibreOffice (soffice) and is skipped if it is not installed.
"""
import os, re, shutil, subprocess, sys, tempfile
from docx import Document
from docx.shared import Mm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "skills", "cv-architect", "scripts", "cv_check.py")
EX = os.path.join(ROOT, "examples")


def run(path, *args):
    p = subprocess.run([sys.executable, CHECK, path, *args], capture_output=True, text=True)
    return p.returncode, p.stdout


def base_doc(bullet_style):
    d = Document()
    s = d.sections[0]; s.page_width, s.page_height = Mm(210), Mm(297)
    for t in ["Ana Ruiz", "ana@example.com · +44 7700 900456", "Executive Summary", "Analyst with five years in finance.",
              "Experience & Achievements", "Analyst, Beta Ltd\tJan 2020 - Present"]:
        d.add_paragraph(t)
    bullets = ["Reduced reporting time across the finance team and three regional offices by automating the weekly pack, saving 12 hours a week.",
               "Helped with month-end tasks.", "Worked on supplier queries.", "Assisted the team with audits."]
    for b in bullets:
        if bullet_style == "word": d.add_paragraph(b, style="List Bullet")
        else: d.add_paragraph("• " + b)
    for t in ["Education & Certifications", "BSc Economics, University of Leeds\tSep 2015 - Jun 2018", "Skills & Tools", "Excel, SQL"]:
        d.add_paragraph(t)
    return d


def test_examples():
    for f, want in [("bad-cv.docx", 2), ("bad-cv.pdf", 2), ("good-cv.docx", 0), ("good-cv.pdf", 0)]:
        code, out = run(os.path.join(EX, f), "--jd", os.path.join(EX, "job-description.txt"), "--market", "uk")
        assert code == want, f"{f}: expected exit {want}, got {code}\n{out}"


def test_word_list_bullets_are_seen(tmp):
    p = os.path.join(tmp, "word-bullets.docx"); base_doc("word").save(p)
    code, out = run(p, "--market", "uk")
    assert "4 bullets" in out, out
    assert "only 25% of bullets are quantified" in out, out
    assert "headings:" not in out, "heading variants like 'Executive Summary' must be accepted\n" + out


def test_wrapped_pdf_bullets(tmp):
    if not shutil.which("soffice"):
        print("  skip: soffice not installed"); return
    p = os.path.join(tmp, "wrap.docx"); base_doc("glyph").save(p)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, p], capture_output=True)
    code, out = run(os.path.join(tmp, "wrap.pdf"), "--market", "uk")
    assert "4 bullets, 25% contain a number" in out, out


def test_bad_arguments_exit_1():
    code, _ = run(os.path.join(EX, "good-cv.docx"), "--market", "xx")
    assert code == 1


if __name__ == "__main__":
    tmp = tempfile.mkdtemp()
    tests = [test_examples, lambda: test_word_list_bullets_are_seen(tmp), lambda: test_wrapped_pdf_bullets(tmp), test_bad_arguments_exit_1]
    names = ["examples", "word list bullets", "wrapped PDF bullets", "bad arguments"]
    for n, t in zip(names, tests):
        t(); print(f"ok  {n}")
    print("all tests passed")
