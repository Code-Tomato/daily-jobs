"""Career sites that publish every open job in one XML feed (<source><job>... with title, requisitionid, url, city, state, country,
category, date, description), the format sites export for job aggregators. One request covers the whole board.

cfg: feed (URL). Only United States jobs are kept.
Example: Cognizant {"feed": "https://careers.cognizant.com/us-en/jobs/xml/?rss=true"}.
"""
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
import ats
from adapters.jsonld import CHROME

US = {"united states", "united states of america", "usa", "us"}

def _date(s):
    try:
        return parsedate_to_datetime(s).date().isoformat()
    except (TypeError, ValueError):
        return ""

def parse(cfg, body):
    root = ET.fromstring(body.lstrip("\ufeff").encode())
    out = []
    for j in root.iter("job"):
        f = lambda k: (j.findtext(k) or "").strip()
        if f("country").lower() not in US or not f("requisitionid"):
            continue
        place = [p for p in (f("city"), f("state")) if p and p.lower() not in US]
        out.append(ats.row(cfg, "xmlfeed", f("requisitionid"), f("title"), ", ".join(place + ["United States"]), f("category"),
                           _date(f("date")), f("url"), ats.strip(f("description"))))
    return out

def xmlfeed(cfg, known=()):
    return parse(cfg, ats.get_text(cfg["feed"], headers=CHROME))

FETCHERS = {"xmlfeed": xmlfeed}
US_FILTERED = {"xmlfeed"}
