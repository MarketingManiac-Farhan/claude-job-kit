# claude-job-kit

![Same CV checked before and after: 11 findings, then a clean pass](assets/hero.png)

**Paste a job posting into Claude. Get a go/no-go score, a scam check, a CV that parses in Workday, and a 2-minute Loom script.** Works in claude.ai with no terminal, and in Claude Code.

No paywall, no email gate, no "comment JOB and I'll DM you the link". It's all here, MIT licensed.

---

## What's inside

| Skill | What it does | Ask Claude |
|---|---|---|
| [`job-fit-gate`](skills/job-fit-gate/SKILL.md) | 90-second triage (GO / FAST / NO), a scored gate card, a scam and ghost-job check, outreach to a named human, one well-timed follow-up, interview drill packs and offer review | "Should I apply to this? [link]" |
| [`cv-architect`](skills/cv-architect/SKILL.md) | Researches the role and employer, then builds an ATS-safe CV (PDF + DOCX) tailored to the posting, UK or US conventions, plus a timed Loom video script | "Tailor my CV to this job and write the Loom script" |
| [`cv_check.py`](skills/cv-architect/scripts/cv_check.py) | A deterministic checker that reads your CV the way a parser does and lists exactly what to fix. No AI, no account, runs offline | `python3 cv_check.py my-cv.pdf --jd job.txt --market uk` |

## See the checker work

A fictional test CV with common mistakes, then the same candidate rewritten with cv-architect (the rewrite adds results a real candidate would supply). Checked as both DOCX and PDF. Files are in [`examples/`](examples/).

```text
examples/bad-cv.docx  [UK]
  note: 4 bullets, 0% contain a number
  note: JD vocabulary coverage: 8/28 frequent terms present (29%)
  [fix] contact: contact details live in the DOCX header/footer; move them into the body (Workday may miss headers)
  [fix] structure: 1 table(s) in DOCX; tables fragment in Workday/Taleo parsers
  [fix] dates: mixed formats ['Month YYYY', 'MM/YYYY']; pick one (Month YYYY recommended) so employment periods parse correctly
  [fix] layout: page size is Letter; UK employers expect A4
  [fix] copy: filler phrases ['results-driven', 'team player', 'responsible for', 'duties included', 'references available on request']; ...
  ...
11 finding(s). Fix and re-run.

examples/good-cv.pdf  [UK]
  note: 1 page(s), 304 words
  note: 8 bullets, 100% contain a number
  note: JD vocabulary coverage: 24/28 frequent terms present (86%)
PASS: no structural or copy findings
```

Full output: [`examples/checker-output.txt`](examples/checker-output.txt).

## Why it's built this way

- **Apart from knockout questions and rules the employer sets, ATS software mostly parses and ranks your CV; a person usually decides.** What actually loses interviews is a CV the parser mangles (columns, tables, contact details in the header), vocabulary that never matches the posting, and generic applications sent into full pipelines. The kit fixes those, not the myth. Details: [`ats-truth.md`](skills/cv-architect/references/ats-truth.md).
- **Nothing is invented.** Every number on your CV comes from you. job-fit-gate keeps a story bank where each figure is marked confirmed or unconfirmed, and only confirmed numbers leave it.
- **You press Send, not the AI.** The skills draft, score and recommend. They never submit applications or send messages on your behalf.
- **Built for people applying across borders.** Remote roles from anywhere, contractor and employer-of-record routes, pay floors in your own currency, and time-zone overlap stated up front. Your rules live in one [`profile.md`](skills/job-fit-gate/references/profile-template.md).

## Install

### claude.ai (no terminal)
1. Download [`dist/cv-architect.zip`](dist/cv-architect.zip) and [`dist/job-fit-gate.zip`](dist/job-fit-gate.zip).
2. In Claude, go to **Customize > Skills**, click **+**, then **+ Create skill** > **Upload a skill**, and upload each zip.
3. Skills need code execution, so make sure **Create and edit files** is on in Settings > Capabilities. Skills are available on Free, Pro, Max, Ultra, Team and Enterprise plans ([Claude help: use skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude)).
4. **Keep your profile.** job-fit-gate saves a `profile.md` (pay floor, location, roles you won't take). claude.ai does not carry files between chats, so add it to a Claude Project, or attach it to each new chat.
5. Start a chat: *"Here's a job posting and my CV. Should I apply?"*

### Claude Code
```bash
git clone https://github.com/MarketingManiac-Farhan/claude-job-kit.git
mkdir -p ~/.claude/skills
cp -r claude-job-kit/skills/* ~/.claude/skills/
```
Then run `claude` in the folder where you keep your CVs and job notes.

### Just the checker
```bash
pip install -r requirements.txt   # python-docx, for .docx files
# PDF files also need poppler: apt install poppler-utils  |  brew install poppler
python3 skills/cv-architect/scripts/cv_check.py your-cv.pdf --jd job.txt --market uk
```
Exit code 0 means pass, 2 means there are findings to fix.

Regression tests (they rebuild the edge cases our reviewers found, such as Word's own list bullets and PDF bullets that wrap): `python3 tests/test_cv_check.py`

## A typical run

1. Paste a posting. **job-fit-gate** checks it against your profile (pay floor, work mode, location, roles you won't take), checks it's a real opening, and returns GO / FAST / NO with a score out of 5.
2. A-tier fit: **cv-architect** researches the employer and role, maps their vocabulary to yours, writes the tailored CV, runs `cv_check.py` until it passes, and writes the Loom script.
3. You apply through the employer's form, and job-fit-gate drafts a short note to the person who owns the hire. You send it.
4. One follow-up after 5 to 7 working days gets drafted when you ask "follow up on my applications". After any call, you get a drill pack for the questions that went badly.

## More from the same set

- [claude-design-director](https://github.com/MarketingManiac-Farhan/claude-design-director): website design direction where every choice cites a source, with offline checks for the look of AI-made sites
- [claude-ux-laws-audit](https://github.com/MarketingManiac-Farhan/claude-ux-laws-audit): a screen-by-screen UX audit against nine UX laws as the research states them, with a code pre-scan
- [claude-shopify-geo-skills](https://github.com/MarketingManiac-Farhan/claude-shopify-geo-skills): Shopify blog articles AI answer engines can quote
- [claude-seo-content-skills](https://github.com/MarketingManiac-Farhan/claude-seo-content-skills): monthly SEO content strategy, writing and client reports from Search Console data
- [claude-authority-stack](https://github.com/MarketingManiac-Farhan/claude-authority-stack): off-page SEO trackers and schema templates

## Credits

- Triage, legitimacy check, story bank and follow-up ideas were adapted from [career-ops](https://github.com/santifer/career-ops) by Santiago Fernández de Valderrama (MIT). No code from it is included. See [NOTICE.md](NOTICE.md). If you live in the terminal and want batch portal scanning, use career-ops; this kit is the lighter, CV-and-application side.
- The single-column CV format follows the long-standing consensus of r/EngineeringResumes and Jake Gutierrez's open-source resume template.

## Contributing

Issues and pull requests are welcome, especially market conventions for countries beyond the UK and US, and new parser quirks you have seen first-hand. Please don't add anything that submits applications automatically.

## License

[MIT](LICENSE). Built by Farhan Arshad, co-founder of Marketing Maniacs.
