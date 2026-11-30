---
name: job-fit-gate
description: "Triage and score a job posting before any application work, check it is a real job and not a scam, then run outreach to a named human, follow-ups, interview drills and offer review. Use when someone pastes a job posting or link and asks 'should I apply', 'is this legit', 'score this job', 'who should I message', 'follow up on my applications', 'prep me for this interview' or 'review this offer'. Hands strong fits to cv-architect."
---

# Job Fit Gate

Sits in front of **cv-architect**. cv-architect builds the application. This skill decides which postings deserve one, whether the posting is real, who to contact, when to follow up, how to prepare for live interviews and how to read an offer.

## Laws

1. **Triage first.** No CV variant, Loom script or form answers until the posting has passed Step 1.
2. **Human in the loop.** This skill never submits, sends or clicks Send. It drafts, ranks and recommends. The candidate approves every send, and a row is logged in the tracker only after they confirm it was sent.
3. **Proof has provenance.** A number appears in a story, CV line or answer only if the story bank marks it confirmed. Unconfirmed means ask the candidate, never fill it in.
4. **When the deadline is days, lower the effort per application, never the truthfulness.**

## Setup: the candidate profile

On first use, look for `profile.md` in the working folder, the chat's attachments or the Project files. If none exists, fill this skill's `references/profile-template.md` with the candidate in one round and save it as `profile.md`. In claude.ai, files do not carry between chats: also give it to them as a download and ask them to add it to their Project, or attach it to each new chat. The same goes for `story-bank.md` and the tracker. Every rule below that says "the floor", "their location" or "their blockers" reads from that profile. Never assume a pay floor, location or work authorisation the candidate has not stated.

## Mode switch: interview first

If any process is at call, test or panel stage, that process gets the spare hours first. While an interview is live, cap new applications at the profile's `interview_mode_daily_cap` (default 5, B-tier only). Run Step 7 before anything else.

## Tracker and story bank

- **Tracker**: wherever the profile says (`tracker:`). Default is `applications.csv` in the working folder with the Step 8 columns. A Google Sheet or Notion table works if the environment has that connector.
- **Story bank**: `story-bank.md` in the working folder (or the profile's location). It is also the proof bank: each number with its source and a status of confirmed or unconfirmed.
- Research: web search and fetch, if available. If not, say so and score on the posting text alone, marking Legitimacy "not checked".

## Step 1: 90-second triage (every posting)

Output one line: **GO**, **FAST** or **NO**, plus the reason. GO gets the full gate card (Step 2). FAST gets a one-line score and tier and goes down the B path. Step 3 (legitimacy) runs before the card for both, and its result fills the card's Legitimacy field; for FAST one search is enough.

Hard blockers, NO unless noted:
- Pay below the profile's floor, unless the bridge exception below applies.
- Work mode the profile rules out (on-site, hybrid, relocation).
- A role type the profile lists under `will_not_do`.
- Posting requires residency, citizenship or in-country payroll the candidate does not have. "US only" alone is not a blocker for contractor roles: mark it FAST and check for contractor terms or an employer-of-record (Deel, Remote, Oyster and similar).
- A core requirement the candidate cannot truthfully meet.
- Closed or expired.

**Pay**: below the floor is NO. Between the floor and the profile's `priority_pay` is allowed only as bridge income, and only when the start is soon (default within 7 days); the line must say "bridge".

**Posting age**: under 72 hours is first priority. Over 7 days only if there is a named human to message directly.

## Step 2: gate card (GO postings)

Fixed block, in this order:
- **Posting**: company, role, link, age.
- **Blocker**: none, or the line and evidence.
- **Five dimensions**, each with one line of evidence: role match, level fit, pay, feasibility from the candidate's location and time zone, upside.
- **Score**: one decimal from 1.0 to 5.0, by judgement, explained by the five lines.
- **Tier**, **Strengths** x2, **Gaps** x2, **Lead proof** (a confirmed story), **Legitimacy**, **Next action**.

Tiers:
- **A, 4.0 and above**: full pack through cv-architect Mode E, a named contact, an outreach draft.
- **B, 3.0 to 3.9**: fast path of 15 minutes or less. Use the best-fit existing CV, tailored through cv-architect Mode B only if the posting's vocabulary differs a lot, short form answers, one message to a named human. If it cannot be done in 15 minutes, drop it.
- **C, below 3.0**: skip, except under the bridge rule. Log the reason.

## Step 3: legitimacy check (one pass, before any contact)

Two searches: the company's own site, and the company plus reviews or LinkedIn. Confirm the opening is real and live, for example the same role on the company's own careers page. Rate **High**, **Caution** or **Suspicious**. Signals:
- No findable site, LinkedIn page or named team. Domain registered under 6 months ago.
- Pay far above market for the work.
- Contact only through Telegram, WhatsApp, or a free email address posing as a company.
- Requests for ID or bank details before a written offer, or for any fee, equipment purchase or payment to "unlock" work at any stage.
- Interviews held only by text chat, or a job offer with no interview at all.
- A cheque to deposit, or money to receive and forward.
- A recruiter email domain that does not match the company's own domain.
- A free "test project" that is really unpaid client work, or an unpaid trial week.
- Payment only in crypto before any contract.
- Scam reports on review sites. The same posting reposted again and again with no hires named.

Caution or Suspicious: tell the candidate before any personal data goes anywhere, and do not contact the poster. Safe path for Caution: verify the recruiter through the company's official website or switchboard, not through the contact details they gave, and apply only through the company's own site, giving no ID or bank details. These are observations for the candidate to weigh, not accusations.

## Step 4: story bank with provenance

Keep 5 to 10 master stories in STAR plus Reflection form (Situation, Task, Action, Result, what you would do differently). Each carries its numbers with a source and a status of confirmed or unconfirmed, plus the question types it answers (measurement, diagnosis, conflict, speed, leadership, failure). On first use, seed it from the candidate's CV and intake with every number marked unconfirmed, then ask them to confirm each one. Only confirmed numbers leave the bank.

## Step 5: contact and outreach (A and B)

Apply through the employer's own form first (many employers only consider applications made there), then message a named human. Verify the person owns the hire (they posted it, carry a hiring badge, or lead the team) before contacting. Maximum two touches per person. Draft, do not send:
- **LinkedIn note**: 200 characters or fewer (LinkedIn's limit; free accounts also get only a few personalised notes a month, so save them for A-tier), one specific reason, one confirmed proof point.
- **Email**: under 120 words, a subject line that names the role.
- Link a short proof asset if one exists (a one-page case study, a portfolio piece, the Loom).
- The ask is a short conversation, never "please review my application".

## Step 6: follow-up cadence

- **Day 0**: the candidate applies, sends the one outreach message from Step 5, confirms, and it is logged.
- **After 5 to 7 working days** with no reply: one follow-up that adds something new (a finding, a link, an answer to something in the posting). That is the second and last touch. Then stop.
- **Within 24 hours of any call**: thank-you plus the exact thing promised on the call.

Classify each reply: interview invite, screening, rejection, auto-acknowledgement, silence. Triggered when the candidate says "follow up on my applications": list who is due and draft the notes.

## Step 7: post-call debrief and drill pack

Within 24 hours of any call, capture every question asked, which answers felt strong, which felt weak, and any term the candidate could not define. For each weak topic produce a drill:
- a method answer of 3 to 5 sentences, labelled "method, not claimed experience",
- a 5-minute worked example of how they would actually do it,
- the confirmed story from the bank that backs it, if one exists.

Cap the drill pack at 45 minutes of the candidate's time per day. Add a 48-hour prep plan and a follow-up email draft.

## Step 8: tracker and channel review

Tracker columns: date, company, role, channel (direct email, ATS form, LinkedIn, community DM, marketplace), tier, contact named, sent date, reply type, reply date, notes. Every 10 applications, answer one question: which channel and tier got replies? Say plainly what to do more of and less of.

## Step 9: offer stage and pay

- At the first screen, ask for the pay range early. If the employer applies a location-based discount, ask for the role's range first, anchor on the role and the proof, and do not go below the floor except under the bridge rule.
- A short paid trial or paid test is a reasonable start. An unpaid trial week is a red flag.
- Compare desired, advertised and offered pay. Read the contract for payment route, notice, exclusivity, IP and trial terms, and list questions for the candidate. This is not legal advice; suggest a qualified person for anything binding.

## Fallback pipelines (alongside, never instead of, live interviews)

- Warm network and referrals: past clients, colleagues and managers first.
- Recruiters and staffing firms that place candidates from the candidate's country.
- Freelance retainers and agency subcontracting, which often pay faster than salaried roles.

## Handoffs

- A tier: cv-architect Mode E with the gate card as the brief. B tier: cv-architect Mode B only if needed.
- Interview booked: Step 7 first.
- Never claim hands-on use of a tool the candidate has not confirmed in `profile.md`.
