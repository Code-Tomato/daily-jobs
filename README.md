# daily-jobs

Search US jobs from employer career sites, refreshed daily. Browse the lists, build a private board on your computer, or pull the data into your own app.

**[Internships](jobs/internships.md) · [New grad and entry level](jobs/new-grad.md) · [Latest data](https://github.com/Code-Tomato/daily-jobs/releases/latest) · [Data format](skills/find-jobs/references/data.md)**

## International students

Start with **[student work options](jobs/international-students.md)**. These postings describe routes for international students, including conditional offers. Check the listed conditions for timing, degree requirements and school approval. A role may accept CPT while excluding OPT or future sponsorship.

For longer-term options, check **[possible visa sponsorship](jobs/sponsorship.md)**. For a wider search, browse **[early-career jobs at past H-1B filers](jobs/sponsor-history.md)**. That list uses employer name matches in [FY2026 Department of Labor data](https://www.dol.gov/agencies/eta/foreign-labor/performance) and skips detected restrictions. A past filing cannot establish eligibility for a specific posting. [See how matching works](skills/find-jobs/references/data.md#interpreting-student-work-and-employer-history).

Run `git pull --ff-only` in the clone to pick up new filters. From `skills/find-jobs/scripts`, try these searches. The filters also work with `setup`.

```sh
python3 jobs.py update
python3 jobs.py search --international-student --level intern,new-grad,entry
python3 jobs.py search --cpt --level intern --no-defense
python3 jobs.py search --opt --level new-grad,entry
python3 jobs.py search --stem-opt
python3 jobs.py search --student-status conditional
python3 jobs.py search --sponsors --level intern,new-grad,entry --no-clearance
python3 jobs.py search --sponsor-history --student-status unknown --needs-sponsorship --level intern,new-grad,entry
```

Choose one of `accepted`, `conditional`, `restricted` or `unknown` for `--student-status`. The labels describe what the parser found. Verify the actual terms, especially when the posting is silent. The OPT search includes pre- and post-completion OPT. STEM OPT requires its own explicit mention.

Jobs labeled **defense-linked** have an employer with defense programs or a title that explicitly indicates defense work. Mixed employers can have civilian roles. Use `--no-defense` to hide flagged listings or `--defense` to see only those listings. The list of employers is incomplete. A security clearance is a separate flag.

## Make your own board

You'll need Git and Python 3.9 or newer. No account or API key required. Put your resume outside this repo and change the path in the last command. Text, Markdown and DOCX work out of the box. PDF needs `pdftotext` from Poppler.

```sh
git clone --depth 1 https://github.com/Code-Tomato/daily-jobs
cd daily-jobs/skills/find-jobs/scripts
python3 jobs.py setup --resume ~/resume.txt --family software,data --level intern,new-grad,entry --open
```

The first run downloads the index and opens your top 30 matches. Click a title to read the employer's posting. Each card shows the terms your resume shares with the job. Check the requirements yourself before applying.

**Next time**, from the same scripts folder, run one command. It checks for a new release, downloads any changes, rereads your resume and rebuilds your board.

```sh
python3 jobs.py refresh --open
```

**Track an application** by replacing `JOB_ID` with the ID on the card. Refresh the browser tab to see the change. The default view hides jobs you've applied to. Choose *Everything* or a specific status to see them.

```sh
python3 jobs.py track 'JOB_ID' applied
```

Other statuses include `saved`, `interviewing`, `offer`, `rejected` and `not-interested`. Use `clear` to remove a status.

<details><summary>Customize your matches and keep your data local</summary>

Rerun `setup` with your full set of preferences to replace a search. Your application history and manual reviews stay intact.

```sh
# Hardware internships in Texas or remote
python3 jobs.py setup --resume ~/resume.docx --family hardware --level intern --state TX --or-remote --open

# Early-career roles with a location, sponsorship and experience filter
python3 jobs.py setup --resume ~/resume.txt --level entry,new-grad --state CA,WA --needs-sponsorship --max-years 2 --open
```

Use `--limit 10` for a smaller list, `--since 7d` for recent postings, or `--no-staffing` to skip staffing agencies. See `python3 jobs.py --help` for fields and filters.

The script applies your filters and compares resume keywords to titles and departments. It checks the top candidates against requirements excerpts and ranks them by shared terms. Check eligibility directly with the employer. Missing fields can pass filters. A review you enter with `verdict` takes precedence over automatic matches.

`setup` and `refresh` only download public job data. Your resume stays where it is. The saved resume path and filters, board, recommendations and tracking history live in `~/job-search`. Keep that folder private. To separate searches, pass the same `--workspace DIR` on every command. The shared download cache is in `~/.cache/daily-jobs`.

</details>

## Today's listings

<!-- stats -->
**672,573 US job postings from 20,828 companies**, updated 2026-12-21 (25,952 first seen that day).

- [International students and practical training](jobs/international-students.md): 178 open, 8 new this week
- [Early careers with possible visa sponsorship](jobs/sponsorship.md): 48 open, 12 new this week
- [Early careers at employers with H-1B filing history](jobs/sponsor-history.md): 10,372 open, 1,170 new this week
- [Internships and co-ops](jobs/internships.md): 16,352 open, 1,463 new this week
- [New grad and entry level](jobs/new-grad.md): 50,693 open, 5,306 new this week

<details><summary>Postings by field</summary>

| Field | Postings |
|---|---:|
| Business, consulting and operations | 134,636 |
| Healthcare | 102,048 |
| Skilled trades, service and retail | 72,980 |
| Sales, marketing and communications | 68,129 |
| Other | 55,507 |
| Software engineering | 51,739 |
| Finance, accounting and banking | 36,093 |
| Mechanical, aerospace and manufacturing | 27,718 |
| Data, ML and AI | 27,161 |
| Hardware, chips and embedded | 18,521 |
| Civil, construction and environmental | 16,804 |
| Product, program and project management | 15,164 |
| HR, legal and policy | 14,108 |
| Other engineering | 9,613 |
| Education | 9,559 |
| Science and research | 7,670 |
| Design and creative | 5,123 |

</details>

1,183 companies are a curated list; 19,645 more were found on the job-board systems with open APIs (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, BambooHR and others) and are checked daily (37 failed on their last check).

<details><summary>Boards with failed or unusual results (older listings kept)</summary>

7-Eleven, AEP, AIG, AMD, AT&T, Abbott, Academy Sports + Outdoors, Accenture, Adobe, Air Liquide, Air Products, Airbus, Albertsons, Alcon, Allstate, Ally Financial, Altera, American Express, American Family Insurance, Ameriprise Financial, Amgen, Analog Devices, Analysis Group, Analysis Group (Data Science), Applied Materials, Applied Medical, Aptiv, Argonne National Laboratory, Arrive Logistics, Arrowstreet Capital, Ascension, Autodesk, Axiom Space, BD, Bank of America, Barclays, Barrios Technology, Barrios Technology (College), Bentley Systems, Blue Origin, Booking.com, Bose, Boston Dynamics, Broadcom, Broadridge, Brookhaven National Laboratory, CME Group, CNA Insurance, CPS Energy, CVS Health, Cadence, Calpine, Canva, Capital Group, Cardinal Health, Caterpillar, Cboe, Celanese, Centene, CenterPoint Energy, Central Health (Travis County), Character.AI, Chewy, Chipotle, Cisco, Citi, City National Bank, Clear Channel Outdoor, Cohesity, Comcast, Constellation Energy, Cook Children's, Corebridge Financial, Covestro, Cox Enterprises, CrowdStrike, Cursor, DNOW, Danaher, Deloitte, Deutsche Bank, Dexcom, Dick's Sporting Goods, Disney, DocuSign, Dow, East Texas A&M University, Edward Jones, Edwards Lifesciences, Electronic Arts, Elevance Health, Enbridge, Entegris, Enverus, Epic Systems, Equifax, FICO, FIS, Fannie Mae, Federal Reserve System, Fidelity Investments, Fifth Third Bank, Flowserve, Fluence Energy, Fluor, FormFactor, Fox Corporation, Fractal Analytics, GE Aerospace, GE HealthCare, GEICO, GM, Gap Inc., Garmin, Gartner, Gilead Sciences, Global Payments, GlobalFoundries, GoodRx, Guardian Life, Guidehouse, Guidewire, H-E-B, HCSC, HP Inc, HPE, Harman, Headspace, Home Depot, Humana, Huntsman, Huron, IQVIA, Illumina, Insulet, Intel, Intercontinental Exchange, Invesco, Jain Global, JetZero, Joby Aviation, John Hancock (Manulife), Johns Hopkins Applied Physics Laboratory, Johnson & Johnson, KLA, KeyBank, Keysight, Kimberly-Clark, Kinder Morgan, Kyndryl, LCRA, LPL Financial, Lattice Semiconductor, Lennox, Lowe's, M&T Bank, MD Anderson, MKS Instruments, MSCI, MUFG Americas, Marathon Petroleum, Marsh McLennan, Marvell, MassMutual, Mastercard, MaxLinear, Mazda North American Operations, McKesson, Medtronic, Mercury Insurance, Methodist Health System, Microchip, Micron, Microsoft, Mizuho Americas, Morgan Stanley, Morningstar, Motorola Solutions, NVIDIA, NXP, Nasdaq, Nationwide, New York Life, Nielsen, Nike, Northern Trust, Northwestern Mutual, ONEOK, Occidental University Recruiting, Old Mission, Onto Innovation, PIMCO, PNC, PTC, Pacific Northwest National Laboratory, Palo Alto Networks, Panasonic North America, Pattern Energy, PayPal, Paychex, Phillips 66, Prairie View A&M University, Princeton Plasma Physics Laboratory, Principal Financial Group, Proofpoint, Prosperity Bank, Protiviti, Prudential, PwC, Q2, Qorvo, Quanta Services, Quantiphi, RELX, RSM US, RTI International, Rady Children's Health San Diego, Rambus, Raymond James, RealPage, Renesas, Repsol, Republic Services, ResMed, RingCentral, Rivian, Rocket Companies, Rockwell Automation, SAS Institute, SIG, Sabre, Samsung Semiconductor, Santander US, Service Corporation International, ServiceNow, ServiceTitan, Sharp HealthCare, Shell, SiFive, Sierra Space, SiriusXM, Snap, Sonos, Sony, Southwest Airlines, Spotify, State Farm, Stryker, Superhuman (Grammarly), Synchrony, T-Mobile, T. Rowe Price, TC Energy, TD Bank, TIAA, Tarleton State University, Tempus, Texas A&M International University, Texas A&M University, Texas A&M University System Offices, Texas A&M University-Kingsville, The Hartford, Thermo Fisher Scientific, Thomson Reuters, Thoughtworks, Thrivent, Tokyo Electron, Topgolf, Trafigura, TransUnion, Travelers, Trimble, Two Sigma, U.S. Bank, UC Irvine, UCAR / NCAR, UCLA, UPS, USAA, United Airlines, Universal Music Group, University of Chicago, University of Texas at Austin, Unum, Valaris, Vanguard, Viasat, Viavi Solutions, Visa, Vistra, Walmart Global Tech, Waste Connections, Wells Fargo, Westat, Westlake, Williams, Wood Mackenzie, Workday, Xcel Energy, ZS Associates, Zillow, bp, eBay, iHeartMedia, xAI.

</details>
<!-- /stats -->

## More ways to use the data

### 1. Ask Claude (the skill)

The `find-jobs` skill downloads the day's data, asks about what you want (roles, internship term or years, places,
visa needs), filters the listings down to a shortlist, reads each one's requirements against your resume, and writes
you a board of strong, good and stretch matches with links. Next time it only shows what's new. The search script runs on your machine with Python 3.9+.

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

[Download the full index](https://github.com/Code-Tomato/daily-jobs/releases/latest/download/jobs.jsonl.gz) or [pull changes since the previous release](https://github.com/Code-Tomato/daily-jobs/releases/latest/download/changes.jsonl.gz). See the [incremental update instructions](skills/find-jobs/references/data.md#incremental-updates) for keeping a database in sync.

Each day's data is a [release](https://github.com/Code-Tomato/daily-jobs/releases/latest): `jobs.jsonl.gz` has one
posting per line with fields parsed from its text (level, minimum years, degree, internship term, pay, remote, states,
job family, sponsorship / citizenship / clearance flags, deadline, minimum GPA).

```python
import gzip, json, urllib.request
urllib.request.urlretrieve("https://github.com/Code-Tomato/daily-jobs/releases/latest/download/jobs.jsonl.gz", "jobs.jsonl.gz")
with gzip.open("jobs.jsonl.gz", "rt", encoding="utf-8") as rows:
    for line in rows:
        job = json.loads(line)
        if job.get("level") == "intern":
            print(job["title"], job["url"])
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
  purpose: its terms forbid automated extraction.
- Closed postings can linger for a few days until their company's next full refresh.
- The parsed fields are heuristics over free text. They're right most of the time; the posting is the authority.
- Postings belong to their employers. This repo only collects public listings and links back to them.

## License

Code: MIT ([LICENSE](LICENSE)). The job postings are the employers' own public listings.
