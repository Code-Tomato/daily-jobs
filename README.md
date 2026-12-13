# daily-jobs

Every US job posting from more than 14,000 companies, scraped fresh every day, plus a Claude skill that reads your
resume and finds the ones you actually qualify for. The companies are the career sites of about 1,000 large employers
(Workday, Oracle, iCIMS, Phenom and others) plus every company we could find on the job-board systems with open APIs:
Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR, Breezy, Rippling, Recruitee, Teamtailor, Pinpoint and Gem.

<!-- stats -->
**663,807 US job postings from 20,705 companies**, updated 2026-12-13 (1,230 first seen that day).

- [Internships and co-ops](jobs/internships.md): 16,975 open, 1,020 new this week
- [New grad and entry level](jobs/new-grad.md): 52,435 open, 4,910 new this week

<details><summary>Postings by field</summary>

| Field | Postings |
|---|---:|
| Business, consulting and operations | 134,803 |
| Healthcare | 106,746 |
| Skilled trades, service and retail | 72,002 |
| Sales, marketing and communications | 57,666 |
| Software engineering | 52,747 |
| Other | 49,773 |
| Finance, accounting and banking | 38,091 |
| Data, ML and AI | 27,385 |
| Mechanical, aerospace and manufacturing | 27,270 |
| Hardware, chips and embedded | 18,488 |
| Civil, construction and environmental | 17,225 |
| Product, program and project management | 15,383 |
| HR, legal and policy | 14,286 |
| Other engineering | 9,664 |
| Education | 9,201 |
| Science and research | 7,822 |
| Design and creative | 5,255 |

</details>

1,028 companies are a curated list; 19,677 more were found on the job-board systems with open APIs (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR and others) and are checked daily (22 failed on their last check).

Curated boards that failed or looked wrong on their last check (their older postings are kept): 7-Eleven, AEP, AIG, AT&T, Abbott, Academy Sports + Outdoors, Accenture, Adobe, Air Liquide, Air Products, Airbus, Albertsons, Alcon, Allstate, Ally Financial, Altera, American Express, Ameriprise Financial, Amgen, Analog Devices, Applied Materials, Aptiv, Argonne National Laboratory, Arrive Logistics, Ascend Performance Materials, Ascension, Autodesk, Axiom Space, BD, Baker Hughes, Bank of America, Barclays, Bentley Systems, BlackRock, Blue Origin, BorgWarner, Boston Dynamics, Broadcom, Broadridge, Brookhaven National Laboratory, CME Group, CNA Insurance, CVS Health, Cadence, Calpine, Canva, Capital Group, CarMax, Cardinal Health, Castleton Commodities, Caterpillar, Cboe, Centene, Chewy, Chipotle, Citi, Clear Channel Outdoor, Cohesity, ConocoPhillips, Cook Children's, Corebridge Financial, Covestro, Cox Enterprises, CrowdStrike, Cursor, DNOW, Danaher, Deloitte, Deutsche Bank, Dexcom, Dick's Sporting Goods, Disney, Dow, ERCOT, Edwards Lifesciences, Elevance Health, Enbridge, Entegris, Equifax, F5, FIS, Fannie Mae, Federal Reserve System, Fermilab, Fidelity Investments, Fifth Third Bank, Flowserve, Fluence Energy, FormFactor, Fox Corporation, Fractal Analytics, GE Aerospace, GE HealthCare, GEICO, GM, Gap Inc., Gartner, Gilead Sciences, Global Payments, GlobalFoundries, GoodRx, Grubhub, Guardian Life, Guidehouse, Guidewire, HCSC, HP Inc, HPE, Harman, Headspace, Helmerich & Payne, Home Depot, Humana, Huron, IQVIA, Illumina, Ingram Micro, Insulet, Intel, Invesco, Jain Global, JetZero, John Hancock (Manulife), Johnson & Johnson, KLA, KeyBank, Kimberly-Clark, Kyndryl, LPL Financial, Lowe's, Lumentum, M&T Bank, MD Anderson, MKS Instruments, MUFG Americas, Marathon Petroleum, Marsh McLennan, Marvell, Mastercard, McKesson, Medtronic, Methodist Health System, Microchip, Micron, Microsoft, Mizuho Americas, Morgan Stanley, Morningstar, Motiva, Motorola Solutions, NVIDIA, NXP, National Laboratory of the Rockies (NREL), Nationwide, Nielsen, Nike, Northern Trust, Northwestern Mutual, ONEOK, Oaktree Capital Management, Occidental, Occidental University Recruiting, Old Mission, Onto Innovation, PIMCO, PNC, PTC, Palo Alto Networks, PayPal, Plains All American, Prairie View A&M University, Priceline, PwC, Q2, Qorvo, Quantiphi, RELX, RSM US, Rackspace, Raymond James, Red Hat, Renesas, Repsol, Republic Services, ResMed, RingCentral, Rockwell Automation, SWBC, Sabre, SailPoint, Samsung Semiconductor, Santander US, Semtech, Service Corporation International, ServiceNow, ServiceTitan, Sharp HealthCare, Shell, Sierra Space, Silicon Labs, Snap, Sonos, Sony, Southwest Airlines, Spotify, Stewart Information Services, Stryker, Synchrony, T-Mobile, T. Rowe Price, TC Energy, TD Bank, TIAA, Target, Tarleton State University, Tempus, Texas A&M AgriLife Extension, Texas A&M International University, Texas A&M Transportation Institute, Texas A&M University, Texas A&M University-Corpus Christi, Texas A&M University-Kingsville, Texas A&M University-San Antonio, Texas A&M University-Texarkana, Texas Mutual Insurance, The Hartford, Thermo Fisher Scientific, Thomson Reuters, Thoughtworks, Thrivent, Tokyo Electron, Trafigura, TransUnion, Transocean, Travelers, U.S. Bank, UCAR / NCAR, USAA, United Airlines, Unity, Universal Music Group, University of Chicago, University of Texas at Austin, Unum, Valaris, Vanguard, Viavi Solutions, Visa, Vistra, WEX, Waste Connections, Wells Fargo, West Texas A&M University, Westlake, Williams, Wood Mackenzie, Workday, Xcel Energy, Yahoo, Zillow, athenahealth, bp, eBay, iHeartMedia, xAI.
<!-- /stats -->

## Three ways to use it

### 1. Ask Claude (the skill)

The `find-jobs` skill downloads the day's data, asks about what you want (roles, internship term or years, places,
visa needs), filters ~260k postings down to a shortlist, reads each one's requirements against your resume, and writes
you a board of strong, good and stretch matches with links. Next time it only shows what's new. No API keys, no
accounts; it runs on your machine with Python 3.9+.

**Claude Code:**

```
/plugin marketplace add Code-Tomato/daily-jobs
/plugin install daily-jobs@daily-jobs
```

Then ask: *"Find me summer 2027 software internships that fit my resume at ~/resume.pdf"*, or *"What's new on the job
board for me?"*

**Grade everything with Jev (optional).** With your own [TypeSafe](https://console.typesafe.ai/keys) API key, the skill
can have Jev, TypeSafe's System One model, read your resume against every posting in the database and rank them all by
eligibility and fit: about $8 per 100,000 postings (it tells you the exact cost first), a few cents a day after that,
with a hard spending cap you set. The script sends your resume file as is; you type the key into a hidden prompt, never into the chat. Details:
[references/jev.md](skills/find-jobs/references/jev.md).

**Other agents** (Codex, Cursor, Gemini CLI, ...): `npx skills add Code-Tomato/daily-jobs`, or copy
[`skills/find-jobs`](skills/find-jobs) into your agent's skills folder (`~/.claude/skills/`, `~/.codex/skills/`, ...).

**No agent:** the skill's script works by hand too.

```sh
git clone --depth 1 https://github.com/Code-Tomato/daily-jobs && cd daily-jobs/skills/find-jobs/scripts
python3 jobs.py update
python3 jobs.py search --level intern --term "summer 2027" --title "software|firmware" --state TX --or-remote
python3 jobs.py show <id>          # requirements excerpt for a posting
python3 jobs.py --help
```

### 2. Browse the lists

[Internships and co-ops](jobs/internships.md) and [new grad and entry-level roles](jobs/new-grad.md), split by field,
newest first, rebuilt every day. Each row links to the posting and flags "no visa sponsorship", "US citizens only" and
"clearance" when the posting says so.

### 3. Use the data

Each day's data is a [release](https://github.com/Code-Tomato/daily-jobs/releases/latest): `jobs.jsonl.gz` has one
posting per line with fields parsed from its text (level, minimum years, degree, internship term, pay, remote, states,
job family, sponsorship / citizenship / clearance flags, deadline, minimum GPA).

```python
import gzip, json, urllib.request
urllib.request.urlretrieve("https://github.com/Code-Tomato/daily-jobs/releases/latest/download/jobs.jsonl.gz", "jobs.jsonl.gz")
jobs = [json.loads(line) for line in gzip.open("jobs.jsonl.gz", "rt")]
```

Fields and formats: [skills/find-jobs/references/data.md](skills/find-jobs/references/data.md).

## The scrapers

[`skills/find-jobs/scripts`](skills/find-jobs/scripts) holds the parsers that build the data, and they ship inside the
skill so you can run them yourself:

- `ats.py` and `adapters/`: 44 job-board systems (Greenhouse, Lever, Ashby, Workday, Oracle, SuccessFactors, Taleo,
  iCIMS, Eightfold, Phenom, Avature, UKG, Dayforce, BrassRing, PeopleAdmin, Apple, Google, ByteDance, any site with
  JSON-LD job pages, and more). Each returns postings in one normalized shape.
- `companies.json`: the ~1,000 curated boards; `companies-found.json`: the boards found on the open-API systems
  (Common Crawl's URL index plus name guesses, each checked against the board's API). Both are scraped every day.
- `signals.py`: the text parsers that pull level, years, degree, pay, term, location and eligibility flags out of a posting.
- `jobs.py scrape "Company"` refetches one company live; `jobs.py find-board "Company" --url <careers page>` works out
  which system a company uses so you can scrape one that isn't listed.

How they work and how to add a company: [references/scraping.md](skills/find-jobs/references/scraping.md). To get a
company into the daily data, open an issue or a pull request with its config line.

## How it's made

A home server runs the scrapers every morning (Central time): new postings from every board, plus a full refresh of
each company at least weekly, which drops closed roles. Then [`tools/publish.py`](tools/publish.py) parses every
posting, rebuilds the lists above and publishes the release. The last 7 daily releases are kept.

## Caveats

- US postings only. Companies behind bot walls (Meta, Tesla, Citadel, IBM...) aren't covered, and Amazon is left out on
  purpose: its terms forbid automated extraction. Defense contractors are left out too.
- Closed postings can linger for a few days until their company's next full refresh.
- The parsed fields are heuristics over free text. They're right most of the time; the posting is the authority.
- Postings belong to their employers. This repo only collects public listings and links back to them.

## License

Code: MIT ([LICENSE](LICENSE)). The job postings are the employers' own public listings.
