# Examples

All people, employers and numbers here are fictional.

- `job-description.txt`: a sample Content Marketing Manager posting for a UK SaaS company.
- `bad-cv.docx`: a typical CV with contact details in the header, a skills table, filler, US spelling and duty bullets.
- `good-cv.docx`: the same fictional candidate rebuilt with cv-architect's rules (A4, 2cm margins, single column). Its results and current job titles stand in for what a real candidate supplies at intake; cv-architect asks for them and never invents them.
- `bad-cv.pdf`, `good-cv.pdf`: the same two files exported to PDF with LibreOffice.
- `checker-output.txt`: what `cv_check.py` says about each.

Run it yourself from the repo root:

```bash
python3 skills/cv-architect/scripts/cv_check.py examples/bad-cv.docx --jd examples/job-description.txt --market uk
python3 skills/cv-architect/scripts/cv_check.py examples/good-cv.docx --jd examples/job-description.txt --market uk
```
