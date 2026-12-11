# daily-jobs

Every US job posting from more than 14,000 companies, scraped fresh every day, plus a Claude skill that reads your
resume and finds the ones you actually qualify for. The companies are the career sites of about 1,000 large employers
(Workday, Oracle, iCIMS, Phenom and others) plus every company we could find on the job-board systems with open APIs:
Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR, Breezy, Rippling, Recruitee, Teamtailor, Pinpoint and Gem.

<!-- stats -->
**660,255 US job postings from 20,735 companies**, updated 2026-12-11 (11,424 first seen that day).

- [Internships and co-ops](jobs/internships.md): 16,895 open, 1,021 new this week
- [New grad and entry level](jobs/new-grad.md): 51,909 open, 5,044 new this week

<details><summary>Postings by field</summary>

| Field | Postings |
|---|---:|
| Business, consulting and operations | 133,848 |
| Healthcare | 105,812 |
| Skilled trades, service and retail | 72,606 |
| Sales, marketing and communications | 57,317 |
| Software engineering | 52,408 |
| Other | 49,458 |
| Finance, accounting and banking | 37,854 |
| Data, ML and AI | 27,300 |
| Mechanical, aerospace and manufacturing | 27,066 |
| Hardware, chips and embedded | 18,320 |
| Civil, construction and environmental | 17,070 |
| Product, program and project management | 15,247 |
| HR, legal and policy | 14,203 |
| Other engineering | 9,617 |
| Education | 9,138 |
| Science and research | 7,713 |
| Design and creative | 5,278 |

</details>

1,028 companies are a curated list; 19,707 more were found on the job-board systems with open APIs (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR and others) and are checked daily (26 failed on their last check).

Curated boards that failed or looked wrong on their last check (their older postings are kept): 7-Eleven, AEP, AIG, AT&T, Abbott, Academy Sports + Outdoors, Accenture, Air Liquide, Airbus, Albertsons, Allstate, Ally Financial, Altera, American Express, American Family Insurance, Ameriprise Financial, Amgen, Analog Devices, Applied Materials, Arrive Logistics, Ascend Performance Materials, Ascension, Austin Community College, Autodesk, BD, Bank of America, Barclays, Bentley Systems, Blue Origin, Broadcom, Broadridge, Brookhaven National Laboratory, CME Group, CNA Insurance, CVS Health, Cadence, Calpine, Canva, Capital Group, CarMax, Cardinal Health, Castleton Commodities, Caterpillar, Cboe, Centene, Chewy, Ciena, Citi, Cohesity, Comcast, ConocoPhillips, Cook Children's, Corebridge Financial, Covestro, Cox Enterprises, CrowdStrike, Cursor, DNOW, Daimler Truck North America, Danaher, Deloitte, Deutsche Bank, Dexcom, Dick's Sporting Goods, Disney, Dow, ERCOT, East Texas A&M University, Edwards Lifesciences, Elevance Health, Enbridge, Entegris, Equifax, Etsy, F5, FICO, FIS, Fannie Mae, Federal Reserve System, Fermilab, Fidelity Investments, Fifth Third Bank, Flowserve, Fluence Energy, Fox Corporation, Fractal Analytics, GE Aerospace, GE HealthCare, GEICO, GM, Gap Inc., Gartner, Gilead Sciences, Global Payments, GlobalFoundries, GoodRx, Grubhub, Guidehouse, HCSC, HP Inc, HPE, Harman, Headspace, Home Depot, Humana, Huntsman, Huron, IQVIA, Insulet, Intel, Invesco, JetZero, John Hancock (Manulife), Johnson & Johnson, KLA, KeyBank, Kimberly-Clark, Kyndryl, LPL Financial, Lattice Semiconductor, Lowe's, M&T Bank, MD Anderson, MKS Instruments, MUFG Americas, Marathon Petroleum, Marsh McLennan, Marvell, MassMutual, McKesson, Medtronic, Methodist Health System, Microchip, Micron, Microsoft, Mizuho Americas, Morgan Stanley, Morningstar, Motorola Solutions, NVIDIA, NXP, Nasdaq, Nationwide, Nielsen, Nike, Northern Trust, Northwestern Mutual, ONEOK, Oaktree Capital Management, Occidental University Recruiting, Old Mission, Onto Innovation, PIMCO, PNC, PTC, Palo Alto Networks, PayPal, Plains All American, Priceline, Protiviti, PwC, Q2, Qorvo, Quantiphi, RELX, RSM US, Rackspace, Raymond James, Red Hat, Renesas, Repsol, Republic Services, ResMed, Rockwell Automation, S&P Global, SWBC, Sabre, Samsung Semiconductor, Santander US, Semtech, Service Corporation International, ServiceNow, ServiceTitan, Sharp HealthCare, Shell, Sierra Space, Silicon Labs, Snap, Sonos, Sony, Southwest Airlines, Spotify, Stryker, Synchrony, T-Mobile, T. Rowe Price, TC Energy, TD Bank, TIAA, Target, Tarleton State University, Tempus, Texas A&M AgriLife Extension, Texas A&M Engineering Experiment Station (TEES), Texas A&M International University, Texas A&M University, Texas A&M University-San Antonio, Texas A&M University-Texarkana, The Hartford, Thermo Fisher Scientific, Thomson Reuters, Thoughtworks, Thrivent, Tokyo Electron, Trafigura, TransUnion, Transocean, Travelers, Trimble, U.S. Bank, USAA, Unity, Universal Music Group, University of Chicago, University of Texas at Austin, Unum, Valaris, Vanguard, Viavi Solutions, Visa, Vistra, Waste Connections, Wells Fargo, Westlake, Wood Mackenzie, Workday, Xcel Energy, Yahoo, Zillow, athenahealth, bp, eBay, iHeartMedia, xAI.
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
