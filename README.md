# daily-jobs

Every US job posting from more than 14,000 companies, scraped fresh every day, plus a Claude skill that reads your
resume and finds the ones you actually qualify for. The companies are the career sites of about 1,000 large employers
(Workday, Oracle, iCIMS, Phenom and others) plus every company we could find on the job-board systems with open APIs:
Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR, Breezy, Rippling, Recruitee, Teamtailor, Pinpoint and Gem.

<!-- stats -->
**641,346 US job postings from 20,419 companies**, updated 2026-12-03 (13,076 first seen that day).

- [Internships and co-ops](jobs/internships.md): 17,042 open, 939 new this week
- [New grad and entry level](jobs/new-grad.md): 49,886 open, 4,203 new this week

<details><summary>Postings by field</summary>

| Field | Postings |
|---|---:|
| Business, consulting and operations | 130,300 |
| Healthcare | 100,427 |
| Skilled trades, service and retail | 69,889 |
| Sales, marketing and communications | 57,274 |
| Software engineering | 51,212 |
| Other | 47,876 |
| Finance, accounting and banking | 36,464 |
| Mechanical, aerospace and manufacturing | 26,925 |
| Data, ML and AI | 26,589 |
| Hardware, chips and embedded | 17,908 |
| Civil, construction and environmental | 16,719 |
| Product, program and project management | 14,669 |
| HR, legal and policy | 14,052 |
| Other engineering | 9,436 |
| Education | 8,987 |
| Science and research | 7,452 |
| Design and creative | 5,167 |

</details>

1,028 companies are a curated list; 19,391 more were found on the job-board systems with open APIs (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR and others) and are checked daily (62 failed on their last check).

Curated boards that failed or looked wrong on their last check (their older postings are kept): AEP, AIG, AT&T, Abbott, Academy Sports + Outdoors, Accenture, Adobe, Air Liquide, Air Products, Airbus, Albemarle, Albertsons, Alcon, Allstate, Ally Financial, Altera, Alteryx, Ambarella, American Express, Ameriprise Financial, Amgen, Applied Materials, Aptiv, Arrowstreet Capital, Ascend Performance Materials, Ascension, Atmos Energy, Austin Community College, Autodesk, BD, Bank of America, Barclays, Bentley Systems, Blue Origin, BorgWarner, Boston Dynamics, Broadcom, Broadridge, CME Group, CNA Insurance, CVS Health, Cadence, Calpine, Canva, Capital Group, Capital One, CarMax, Cardinal Health, Caterpillar, Centene, Chewy, Chipotle, Ciena, Citi, Comcast, Corebridge Financial, Covestro, Cox Enterprises, Cursor, DNOW, Daimler Truck North America, Danaher, Deloitte, Deutsche Bank, Dexcom, Disney, ERCOT, East Texas A&M University, Edwards Lifesciences, Elevance Health, Enbridge, Equifax, Etsy, Expedia Group, F5, FICO, FIS, FactSet, Fannie Mae, Federal Reserve System, Fidelity Investments, Fifth Third Bank, Flowserve, Fluence Energy, Fox Corporation, Fractal Analytics, GE Aerospace, GE HealthCare, GM, Gap Inc., Gartner, Gilead Sciences, Global Payments, GlobalFoundries, GoodRx, Guardian Life, Guidehouse, HCSC, HP Inc, HPE, Harman, Home Depot, Houston Methodist, Humana, Huntington Bank, Huron, IQVIA, Illumina, Ingram Micro, Insperity, Insulet, Intel, Invesco, JetZero, John Hancock (Manulife), Johnson & Johnson, KLA, KeyBank, Kyndryl, LPL Financial, Lowe's, Lumentum, M&T Bank, MD Anderson, MKS Instruments, MUFG Americas, Marathon Petroleum, Marsh McLennan, Marvell, Mastercard, Mazda North American Operations, McKesson, Medtronic, Methodist Health System, Microchip, Micron, Mizuho Americas, Morgan Stanley, Morningstar, Motorola Solutions, NVIDIA, NXP, National Laboratory of the Rockies (NREL), Nationwide, Nielsen, Nike, Northern Trust, Northwestern Mutual, ONEOK, Occidental, Occidental University Recruiting, Old Mission, Onto Innovation, PIMCO, PNC, PTC, Palo Alto Networks, PayPal, Petco, Plains All American, Port Houston, Prairie View A&M University, Proofpoint, PwC, Qorvo, Quantiphi, RELX, RSM US, Rady Children's Health Orange County (CHOC), Raymond James, Repsol, Republic Services, ResMed, RingCentral, Rocket Companies, Rockwell Automation, SAP, SWBC, SailPoint, Salesforce, Samsung Semiconductor, Santander US, Service Corporation International, ServiceTitan, Shell, Shriners Children's, Sierra Space, Silicon Labs, Snap, Sonos, Sony, Southwest Airlines, Synchrony, T-Mobile, T. Rowe Price, TC Energy, TD Bank, TIAA, Target, Tarleton State University, Tempus, Texas A&M AgriLife Extension, Texas A&M AgriLife Research, Texas A&M Engineering Experiment Station (TEES), Texas A&M International University, Texas A&M University, Texas A&M University System Offices, Texas A&M University-Corpus Christi, Texas A&M University-Kingsville, Texas A&M University-San Antonio, The Hartford, Thermo Fisher Scientific, Thomson Reuters, Thoughtworks, Thrivent, Tokyo Electron, Trafigura, TransUnion, Travelers, U.S. Bank, USAA, Unity, University of Chicago, University of Texas at Austin, Unum, Valaris, Venture Global, Verizon, Viavi Solutions, Visa, Vistra, WEX, Waste Connections, Wells Fargo, West Texas A&M University, Wolfspeed, Wood Mackenzie, Workday, Xcel Energy, Yahoo, Zendesk, Zillow, Zoom, athenahealth, bp, eBay, iHeartMedia, xAI.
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
