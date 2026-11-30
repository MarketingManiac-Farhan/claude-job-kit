# cv_check.py

Deterministic ATS-parseability and quality gate for a finished CV. No AI, no account, runs offline.

```bash
python3 cv_check.py your-cv.pdf --jd job.txt --market uk
```

Exit 0 = pass, 2 = findings to fix, 1 = bad arguments or unreadable file. Needs `python-docx` for .docx and poppler (`pdftotext`, `pdfinfo`) for .pdf.
