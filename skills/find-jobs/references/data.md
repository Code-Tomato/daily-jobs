# The dataset

Published every day as a GitHub release of Code-Tomato/daily-jobs named `data-YYYY-MM-DD` (the last 7 are kept; the
newest is always `releases/latest`). `jobs.py update` downloads it; you can also use it directly.

| asset | what |
|---|---|
| `meta.json` | date, counts, levels and families, and every company's board status (`ok`, `failed`, `suspicious`) and last full refresh |
| `jobs.jsonl.gz` | one posting per line (fields below), ~32 MB |
| `changes.jsonl.gz` | incremental update from the previous release, when available |
| `excerpts.bin`, `excerpts.dict` | each posting's eligibility excerpt, compressed one by one; a row's `x: [offset, length]` locates it |

## Incremental updates

Use `python3 jobs.py update` to maintain a local copy. It skips unchanged releases, checks the reconstructed index against a SHA-256 digest and falls back to the full file after a missed release or a bad patch. Use `--force` to start over. To export matching rows from that cache, run `python3 jobs.py search --family software --level intern --all --json`.

For your own importer, read [the latest metadata](https://github.com/Code-Tomato/daily-jobs/releases/latest/download/meta.json) and compare its `tag` to your saved tag. Tags can have a suffix for a second release on the same day. Download assets from `https://github.com/Code-Tomato/daily-jobs/releases/download/<tag>/` so the files all come from the same release.

- Start with `jobs.jsonl.gz`. Key your records by `id`. Store application history separately.
- If `changes.base` matches your saved tag, download `changes.jsonl.gz`. The first patch (December 16, 2026) has its base in the patch header only. If no compatible patch exists, replace the listings with a fresh snapshot.
- Process the gzip file as UTF-8 JSON Lines. Verify the header and the final record before saving the new tag. Commit the rows and tag together.

| `op` | Contents |
|---|---|
| `header` | `version` (1), `base` (your tag) and `target` (the new tag) |
| `added`, `changed` | `job` contains the complete current row. Insert or replace by `job.id`. |
| `removed` | `id` left the snapshot. Keep any personal history attached to it. |
| `copy` | Unchanged posting fields. Ignore this for a listings-only database that discards `x`. |
| `end` | Counts by operation and `sha256` of the exact uncompressed target index |

A listing counts as changed if its index fields other than `x` change. Changes to excerpt text alone don't count. An ID can return after an absence, so the added count may differ from the first-seen count.

If you use excerpts, **never reuse old offsets**. [The reference client](../scripts/changes.py) rebuilds the index in target order. Each `copy` starts at zero-based line `start` of the old index and gives the new compressed excerpt `lengths` of consecutive rows. The new offset is the sum of all earlier lengths in the target, including added and changed rows. Fetch the new dictionary and use only excerpts for the new tag.

## Posting fields

Always present: `id`, `company`, `title`, `location`, `url`, `posted` (the board's date, may be empty), `seen` (the date
the scraper first saw it), `ats`, `category` (department, may be empty), `x`.

Present only when they say something (missing means unknown, false or empty):

| field | values | parsed from |
|---|---|---|
| `level` | intern, new-grad, entry, mid, senior, manager | title first ("Intern", "New Grad", "Engineer II", "Senior"), then the required years (≤1 entry, ≤4 mid, else senior) |
| `years` | integer | the largest "N+ years ... experience" among the required (not preferred) lines; with "HS + 8 or BS + 4 years", the bachelor's figure |
| `degree` | hs, associate, bs, ms, phd | the lowest degree the required lines name ("Bachelor's or Master's" is bs; "pursuing a PhD" is phd) |
| `term` | "Summer 2027" | internship and new-grad postings: the title, else the first term the text names |
| `pay` | [low, high, unit], unit hour/year/month/week | dollar ranges near pay words; bonuses, relocation and funding amounts are skipped |
| `remote` | remote, hybrid, onsite | the location and title, then clear sentences in the text |
| `states` | ["TX", "CA"] | state codes, state names and well-known cities in the location |
| `family` | software, data, hardware, mechanical, civil, science, healthcare, finance, product, business, sales, design, people, education, trades, engineering (other engineering) | the title (first matching family wins, then broader fallback words), else the category |
| `student_work` | string array | Routes mentioned positively or conditionally. Values include CPT, OPT, pre-completion OPT, post-completion OPT, STEM OPT and international students. A general invitation alone does not establish a specific route. |
| `student_condition` | string | Short clause from the posting explaining a route. Read the full posting for all requirements. |
| `student_excluded` | string array | Explicitly excluded routes. The same listing can accept CPT and exclude OPT. |
| `h1b_history` | object | Matched employer name (`employer`), count of certified H-1B labor condition applications (`cases`) and reporting `period`. No inference of student eligibility, current sponsorship, approved visas or hires. |
| `visa_sponsorship` | true | Positive language such as “we sponsor visas” or “visa sponsorship may be available”. Confirm the specific position with the employer. |
| `defense` | true | Known defense-linked employer or matching job title. A mixed employer can offer civilian work. This list is incomplete and separate from clearance. |
| `no_sponsor` | true | "will not sponsor", "without sponsorship now or in the future", "not eligible for visa sponsorship" |
| `citizen` | true | "must be a US citizen", "US persons" (ITAR/EAR), "citizens or permanent residents only"; equal-opportunity boilerplate ignored |
| `clearance` | true | a required security clearance (active, or the ability to obtain one) |
| `deadline` | YYYY-MM-DD | "apply by", "applications close", "deadline" followed by a date |
| `gpa` | "3.0" | a stated minimum GPA |

The parsers are in `scripts/signals.py`. They are heuristics over free text, right most of the time; the excerpt and
the posting are the authority.

## Without the script

```python
import gzip, json, urllib.request
releases = "https://github.com/Code-Tomato/daily-jobs/releases"
with urllib.request.urlopen(f"{releases}/latest/download/meta.json") as resp:
    tag = json.load(resp)["tag"]
base = f"{releases}/download/{tag}"
urllib.request.urlretrieve(f"{base}/jobs.jsonl.gz", "jobs.jsonl.gz")
with gzip.open("jobs.jsonl.gz", "rt", encoding="utf-8") as lines:
    rows = map(json.loads, lines)
    interns = [r for r in rows if r.get("level") == "intern" and "TX" in r.get("states", [])]
```

pandas: `pd.read_json("jobs.jsonl.gz", lines=True)`.

One excerpt by HTTP range (use the release tag from `meta.json`, so offsets match):

```python
import zlib, urllib.request
zdict = urllib.request.urlopen(f"{base}/excerpts.dict").read()
off, n = row["x"]
req = urllib.request.Request(f"https://github.com/Code-Tomato/daily-jobs/releases/download/{tag}/excerpts.bin",
                             headers={"Range": f"bytes={off}-{off + n - 1}"})
text = zlib.decompressobj(-15, zdict=zdict).decompress(urllib.request.urlopen(req).read()).decode()
```

## Coverage and freshness

- US postings only (non-US rows are dropped by `ats.is_us`, a string match on the location).
- New postings are added every day. Closed ones drop out when their company gets a full refresh, at least weekly, so a
  posting can linger for a few days after it closes. `meta.json` has each board's last full refresh.
- A board that fails or suddenly returns far fewer postings keeps its previous rows and is marked `failed` or
  `suspicious` in `meta.json`.
- Not covered: Amazon (terms forbid automated extraction), sites behind bot walls (Meta, Tesla, Citadel, IBM...),
  and companies outside both `scripts/companies.json` and `scripts/companies-found.json`.


## Interpreting student work and employer history

For `--student-status`, a positive route with a matched condition is `conditional`. Other positive matches are `accepted`. Without a positive route, a detected exclusion, citizenship requirement or clearance requirement is `restricted`. Everything else is `unknown`. Each category describes text matches. Confirm eligibility with the employer. A prohibition on sponsorship does not by itself exclude practical training.

Employer history uses the [Department of Labor disclosure files](https://www.dol.gov/agencies/eta/foreign-labor/performance) for FY2026. The importer keeps the last reported disposition for each case number across the four quarterly files, then counts certified H-1B cases only. Name matching ignores capitalization, commas, periods and common legal suffixes. It skips short names and ambiguous matches. This can miss subsidiaries and can conflate employers with identical names. Check the legal employer before relying on a match. The data is a fixed annual snapshot.


## Board freshness

In `meta.json`, look up `boards[company]`. The primary board's `checked` date describes the latest attempt and `full_refresh` records the last complete scan for closed postings. Scheduled Workday checks usually scan up to two pages and keep previously known rows. A deferred check leaves the previous dates in place. A failed or suspicious primary scan keeps the last usable listings.

An optional `supplement_checked` date records the last successful check of an employer's separate student job feed. For HPE and T-Mobile these are public careers sitemaps with structured job pages. This limited check can add postings while the primary board remains stale. It cannot certify that every older job is still open.
