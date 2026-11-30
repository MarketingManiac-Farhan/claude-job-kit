# ATS Truth (2026): what parsers do, what they do not do, and the platform quirks that matter

## The myth and the reality
Myth: an AI reads the CV and rejects it before a human sees it.
Reality (Greenhouse, Workday, Ashby, Lever, iCIMS, Taleo, SAP SuccessFactors): the system parses the file into structured fields, stores it, optionally ranks it against the posting, and a recruiter works the list. Most ATS do not reject on CV content by default. Automatic rejections come from knockout questions or rules the employer sets, and some employers add AI screening tools on top (Workday's HiredScore is one; Mobley v. Workday is a live US lawsuit over AI screening). UK data law lets candidates contest significant automated decisions and ask for human review. Recruiters at many employers still open the original file and read it.

What does happen:
1. Parse failure: the parser fragments or drops text, so the structured record is wrong. A qualified candidate then looks unqualified in search and ranking.
2. Ranking and search: some platforms rank semantically against the posting, and many recruiters still search exact keywords. Exact employer vocabulary used once in a true sentence beats repeated keywords.
3. Knockout questions on the application form (visa, certification, location). These are the real automatic filters.
4. Human triage: a short first pass (Ladders' 2018 study of 30 recruiters averaged 7.4 seconds; a rough guide). Relevance and clarity decide.

## Platform quirks
- **Workday** (used by over 40% of Fortune 500 companies, per Jobscan's 2026 ATS report): strict text parser. Multi-column layouts, tables, text boxes and graphics fragment the text. May miss headers and footers, so contact details there can be lost. Keep everything single column in the body. Fills its own form from the parse; candidates should correct the auto-filled fields.
- **Greenhouse** (largest share in tech and mid-market): clean upload, recruiters read the actual file; AI matching surfaces but does not remove. Focus on honest form answers and clear qualifications.
- **Ashby, Lever**: modern parsers, tolerant of clean design, still single-column safest.
- **Taleo, older iCIMS, SuccessFactors** (banks, legacy enterprises): the most fragile parsers. Plain formatting, standard headings, no tables, DOCX often parses better than PDF.
- **Detecting the platform**: URL contains myworkdayjobs.com, greenhouse.io, lever.co, ashbyhq.com, icims.com, taleo.net, successfactors.

## Rules that survive every platform
- Single column. No tables for layout. No text boxes. No sidebars.
- Contact details in the body, first lines of page one.
- Standard headings on their own line: Personal Statement / Profile / Summary, Experience / Work Experience, Education, Skills / Key Skills, Certifications.
- One date format, Month YYYY, start and end on each role; "Present" for current.
- Real selectable text. Embedded fonts. No scanned images, no information carried only in icons or graphics.
- PDF is fine for modern platforms; submit DOCX when the form asks for it or when the platform is Taleo-era. Keep both.
- File name: Firstname-Lastname-CV.pdf. No spaces, no "final_v3".
- A job title line under the name matching the posting's title (or the closest honest equivalent) helps, because recruiters search by job title.
