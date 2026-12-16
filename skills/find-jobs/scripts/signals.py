"""Parsing algorithms that turn a job posting's text into facts you can filter on.

Every function takes plain text (or a posting row) and returns a small value; nothing here touches the network. The daily
export runs `facts(row)` on every posting, so the published data already carries these fields (see references/data.md):

    level      intern | new-grad | entry | mid | senior | manager | "" (title and years say nothing)
    years      minimum years of experience the posting requires, or None
    degree     lowest degree the posting requires: hs | associate | bs | ms | phd, or None
    clearance  True when a security clearance is required
    citizen    True when the role is limited to US citizens / US persons / permanent residents
    no_sponsor True when the posting says it will not sponsor a work visa
    pay        [low, high, unit] with unit hour | year | month | week, or None
    term       internship term such as "Summer 2027", or None
    remote     remote | hybrid | onsite | ""
    states     US state codes found in the location, e.g. ["TX", "CA"]
    family     job function guessed from the title: software, data, hardware, mechanical, ... (see FAMILIES)
    deadline   application deadline as YYYY-MM-DD, or None
    gpa        minimum GPA as a string ("3.0"), or None

`excerpt(row)` picks the lines of a long posting that matter for eligibility and fit (qualifications, degree, years, class
standing, graduation window, authorization, place), so an agent can judge a posting from ~1,800 characters instead of 6,000.

All of these are heuristics over free text. They are right most of the time and meant for narrowing a search, not for
the final call: read the posting (or its excerpt) before telling someone they qualify.
"""
import re
import json
from pathlib import Path
from functools import lru_cache
from datetime import date

# --- text helpers -----------------------------------------------------------------------------------------------------

def _pieces(text):
    """Text split into short lines: on newlines and bullets, long lines further into sentences."""
    out = []
    for line in re.split(r"\n|•|\s\*\s|\s·\s", (text or "").replace("\xa0", " ")):
        line = " ".join(line.split())
        for s in (re.split(r"(?<=[.!?;])\s+(?=[A-Z(])", line) if len(line) > 300 else [line]):
            if len(s) > 350:  # cut a long sentence around its visa / citizenship / clearance words, not at a fixed length
                m = _KEEP.search(s)
                if m and m.end() > 330:
                    a = max(0, m.start() - 160)
                    s = ("…" if a else "") + s[a:a + 340].strip() + "…"
                else:
                    s = s[:349] + "…"
            if len(s) > 2:
                out.append(s)
    return out


_KEEP = re.compile(r"sponsor|visa\b|citizen|clearance|authoriz|permanent resident|green card|u\.?s\.? persons?|itar|export control", re.I)


_PREFERRED = re.compile(r"\b(prefer\w*|desir\w*|nice[- ]to[- ]have|bonus|a plus|is a plus|ideal(ly)?|advantage\w*|strongly considered|"
                        r"would be great|helpful|pluses|good to have)\b", re.I)
_PREF_HEAD = re.compile(r"^\W*(preferred|desired|bonus|nice[- ]to[- ]haves?|additional|plus(es)?|ideal\w*)\b.{0,40}$|"
                        r"^\W*(?:what would make you stand out|it would be great if|we'?d love|extra credit)", re.I)
_REQ_HEAD = re.compile(r"^\W*(?:basic |minimum |required |key |must[- ]have |mandatory )?(?:qualifications?|requirements?|"
                       r"what you(?:'ll| will)? (?:need|bring|have)|who you are|about you|you (?:have|bring|are)|must[- ]haves?)\b", re.I)


def requirement_lines(row):
    """(required, preferred) lists of lines. Uses the board's own split when it has one (basic/preferred fields);
    otherwise walks the description, tracking whether the current section is a preferred one."""
    if row.get("basic"):
        basic = _pieces(row["basic"])
        return [p for p in basic if not _PREFERRED.search(p)], _pieces(row.get("preferred")) + [p for p in basic if _PREFERRED.search(p)]
    req, pref, in_pref = [], [], False
    for p in _pieces(row.get("description")):
        if _PREF_HEAD.search(p) and len(p) < 120:
            in_pref = True
            continue
        if _REQ_HEAD.search(p) and len(p) < 120:
            in_pref = False
            continue
        (pref if in_pref or _PREFERRED.search(p) else req).append(p)
    return req, pref


# --- level and years -------------------------------------------------------------------------------------------------

INTERN = re.compile(r"\b(?:intern(?:ship)?s?|co[- ]?ops?|summer (?:analyst|associate|student|scholar|undergraduate|program)|"
                    r"apprentice(?:ship)?s?|externs?(?:hip)?|student (?:worker|assistant|researcher|trainee|employee|technician|engineer)|"
                    r"undergraduate research|research (?:intern|student)|working student|placement student|industrial placement)\b", re.I)
NEW_GRAD = re.compile(r"\b(?:new[- ]?grad(?:uate)?s?|new college grad\w*|recent (?:college )?grad\w*|university grad\w*|college grad\w*|"
                      r"graduate (?:program|scheme|engineer|trainee|rotation\w*|development)|early[- ]?(?:career|talent|in[- ]career)|"
                      r"campus (?:hire|hiring)|class of 20\d\d|20\d\d (?:start|grad\w*)|(?:leadership |professional )?development program|"
                      r"rotational|rotation program|residency program|fellowship program|associate program|analyst program|"
                      r"entry[- ]level program|university (?:hire|recruit\w*)|grad(?:uate)? hire|\bNCG\b|\bRCG\b|"
                      r"(?:nurse|nursing|rn|pharmacy|pharmacist|clinical) residency|graduate nurse|\bGN\b|nurse (?:fellowship|extern))\b", re.I)
_MANAGER = re.compile(r"\b(?:director|head of|vp|svp|evp|avp|vice president|chief|cxo|cto|cfo|ceo|coo|president|supervisor|superintendent|"
                      r"general manager|(?:engineering|software|hardware|people|team|program management|development|store|branch|"
                      r"department|area|regional|district|plant|site|office|operations|practice|delivery|unit|nurse) manager|"
                      r"manager,|manager of|managing director|partner)\b", re.I)
_SENIOR = re.compile(r"\b(?:senior|sr\.?|staff|principal|distinguished|fellow|lead|leader|expert|master|architect|specialist (?:iii|iv|v)|"
                     r"(?:engineer|developer|scientist|analyst|designer|specialist|consultant|technician|administrator|accountant|associate)"
                     r"\s+(?:iii|iv|v|vi|3|4|5|6)|level\s*[3-9]|l[5-9]|ic[4-6]|e[5-8])\b", re.I)
_ENTRY = re.compile(r"\b(?:junior|jr\.?|entry[- ]?level|entry|graduate|trainee|apprentice|beginner|"
                    r"(?:engineer|developer|scientist|analyst|designer|specialist|consultant|technician|administrator|accountant|programmer)"
                    r"\s+(?:i|1)|level\s*1|associate (?:\w+ )?(?:engineer|developer|scientist|analyst|programmer|consultant|designer|"
                    r"product manager|technologist|researcher|accountant|software))\b", re.I)
_MID = re.compile(r"\b(?:(?:engineer|developer|scientist|analyst|designer|specialist|consultant|technician|administrator|accountant|programmer)"
                  r"\s+(?:ii|2)|level\s*2|intermediate|mid[- ]level)\b", re.I)

_NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
            "twelve": 12, "fifteen": 15}
_N = r"(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen)"
_YEARS = re.compile(r"(?:(?:at least|minimum(?: of)?|min\.?|over|more than)\s+)?" + _N +
                    r"(?:\s*(?:\+|plus))?(?:\s*(?:-|–|—|to|or)\s*" + _N + r")?(?:\s*\(\d+\))?\s*(?:\+\s*)?(?:or more\s+)?"
                    r"(?:full[- ]time\s+|professional\s+|relevant\s+|related\s+|industry\s+|post[- ]graduate\s+|progressive(?:ly)?\s+|"
                    r"hands[- ]on\s+|practical\s+|work(?:ing)?\s+|technical\s+|direct\s+|prior\s+|total\s+|combined\s+)*"
                    r"(?:years?|yrs?)\b(?:\s*['’]\s*)?(?!\s*(?:old|of age|ago|or older|or over|and older|and over|in business|in operation|of history|of (?:service|serving)|of (?:full[- ]time )?(?:study|school|college|university|undergrad\w*|coursework|academic\w*|enrollment|degree)))"
                    r"(?=[^.;\n]{0,80}\b(?:experience|exp\b|background|track record|working|work(?:ing)? (?:in|with|on)|developing|"
                    r"designing|building|programming|coding|in (?:a|an|the)\b|of\b|with\b|as\b|post\b|after\b|beyond\b))", re.I)
_YEARS_NOT = re.compile(r"\b(?:we have|we'?ve|our|company|founded|history|since|for over|serving|served|in business|legacy|anniversary|"
                        r"within|commit\w* to (?:stay|remain)|remain in|stay in|contract|duration|term of|program (?:lasts|is)|"
                        r"\d+[- ]year (?:program|rotation|degree)|graduat\w* (?:in|within)|degree program|"
                        r"age|old|retire|vesting|warranty|guarantee|lease|complet\w*|finish\w*)\b", re.I)


_BACHELOR = re.compile(r"bachelor|baccalaur|\bB\.?S\.?\b|\bB\.?A\.?\b|\bBSc\b|\bBS(?:N|E|EE|ME|CS|CE)\b|undergraduate degree|4[- ]year degree", re.I)


def _num(s):
    return int(s) if s.isdigit() else _NUMWORD[s.lower()]


_ALT = re.compile(r"\s+or\s+(?=(?:an?\s+|with\s+(?:an?\s+)?)?(?:high school|h\.s\.|ged\b|associate|adn\b|master|m\.?s\.?\b|"
                  r"ph\.?\s?d|doctor|bachelor|b\.?s\.?\b|b\.?a\.?\b|bsn\b|diploma|equivalent))", re.I)
_MONTHS_EXP = re.compile(r"\b(\d{1,2})\s*\+?\s*months?\s+(?:of\s+)?(?:[\w-]+\s+){0,3}experience", re.I)


def years(row):
    """Minimum years of experience the posting requires (the largest 'N+ years ... experience' among its required lines,
    which for 'BS + 4 years or MS + 2 years' is the bachelor's bar), or None when it states none. Each alternative of
    "Bachelor's + 1 year OR high school + 4 years" carries its own degree; "12 months of experience" is a year."""
    req, _ = requirement_lines(row)
    found = []  # (years, clause names a bachelor's)
    for line in req:
        low = line.lower()
        if "year" not in low and "yr" not in low and "month" not in low:
            continue
        for clause in _ALT.split(line):
            bs = bool(_BACHELOR.search(clause))
            for m in _YEARS.finditer(clause):
                before = clause[max(0, m.start() - 50):m.start()]
                if _YEARS_NOT.search(before):
                    continue
                lo = _num(m.group(1))
                if lo <= 15:
                    found.append((lo, bs))
            for m in _MONTHS_EXP.finditer(clause):
                if int(m.group(1)) >= 12 and not _YEARS_NOT.search(clause[max(0, m.start() - 50):m.start()]):
                    found.append((int(m.group(1)) // 12, bs))
    if not found:
        return None
    with_bs = [y for y, bs in found if bs]  # "HS + 8 years, or BS + 4 years, or MS + 2": the bachelor's bar
    return max(with_bs or [y for y, _ in found])


def level(row, yrs=None):
    """intern / new-grad / entry / mid / senior / manager from the title first, then the required years; "" when neither
    says anything. The title wins: a "Senior" role is senior even when it asks for 2 years."""
    title = row.get("title") or ""
    if INTERN.search(title) and not re.search(r"\b(?:intern(?:ship)? (?:program )?(?:manager|coordinator|director|recruiter|lead))\b", title, re.I):
        return "intern"
    if NEW_GRAD.search(title) and not re.search(r"program (?:manager|management|coordinator|director|lead|specialist)|recruit|"
                                                 r"university relations|campus (?:relations|partnerships)", title, re.I):
        return "new-grad"
    if _MANAGER.search(title):
        return "manager"
    if _SENIOR.search(title):
        return "senior"
    if _ENTRY.search(title):
        return "entry"
    if _MID.search(title):
        return "mid"
    if yrs is None:
        return ""
    return "entry" if yrs <= 1 else "mid" if yrs <= 4 else "senior"


# --- degree, authorization, clearance --------------------------------------------------------------------------------

_DEGREES = [  # word forms ignore case; abbreviations (BS, MS, PhD...) must be written in capitals, so "be" or "ms" in prose never count
    ("hs", re.compile(r"\b(?:high school|secondary school|h\.s\. diploma)|(?-i:\bGED\b|\bHSD\b)", re.I)),
    ("associate", re.compile(r"\bassociate'?s?(?: degree| of (?:science|arts|applied))|associate[’']s degree|(?-i:\bA\.?A\.?S\.?\b)", re.I)),
    ("bs", re.compile(r"\b(?:bachelor|baccalaureate|undergraduate degree|(?:4|four)[- ]year (?:college |university )?degree)|bachelor[’']s|"
                      r"(?-i:\b(?:BS|B\.S\.|BA|B\.A\.|BSc|B\.Sc\.|BSEE|BSME|BSCS|BSE|BEng|B\.Eng\.?|B\.E\.|B\.Tech|BTech)(?![\w]))", re.I)),
    ("ms", re.compile(r"\b(?:master'?s?|master[’']s|graduate degree|advanced degree|graduate (?:program|student|school|studies))\b|"
                      r"(?-i:\b(?:MS|M\.S\.|MSc|M\.Sc\.|MEng|M\.Eng\.?|MBA|M\.B\.A\.|MSEE|MSCS|MPH|MPA)(?![\w]))", re.I)),
    ("phd", re.compile(r"\b(?:ph\.\s?d\.?|phd|doctorate|doctoral degree|doctoral)\b|(?-i:\bD\.Phil\b)", re.I)),
]
_DEGREE_CTX = re.compile(r"degree|diploma|graduat|pursu|enroll|equivalent|major|field of study|related field|discipline|required|"
                         r"minimum|or higher|or above|candidate|student|program|(?-i:\bin [A-Z])", re.I)
_ORDER = ["hs", "associate", "bs", "ms", "phd"]
_PURSUING = re.compile(r"pursu|enrol|currently (?:in|attending|working toward)|working toward|candidates? for|student", re.I)
_DEGREE_HINT = re.compile(r"bachelor|baccalaur|master|ph\.?\s?d|doctor|degree|diploma|high school|secondary school|graduate|"
                          r"(?-i:\b(?:GED|BS|BA|BSc|BSE|BEng|MS|MSc|MEng|MBA|MPH|PhD|AAS)\b|\b[BM]\.[SAE])", re.I)


def degree(row):
    """Lowest degree named in the posting's required lines: "Bachelor's or Master's" is bs, "PhD in ..." is phd. None when no
    degree is named. Pursuing counts: an internship for "students pursuing a PhD" is phd."""
    req, _ = requirement_lines(row)
    found, pursued = set(), set()
    for line in req:
        if not _DEGREE_HINT.search(line) or not _DEGREE_CTX.search(line):
            continue
        for part in re.split(r"(?<=[.;])\s+", line):
            names = {name for name, rx in _DEGREES if rx.search(part)}
            found |= names
            if _PURSUING.search(part):
                pursued |= names
    # "BS in CS. Currently enrolled in an MS or PhD program": the degree being pursued is the gate
    if pursued:
        return min(pursued, key=_ORDER.index)
    return min(found, key=_ORDER.index) if found else None


# A required security clearance; ITAR / export-control "US person" rules are not a clearance (see `citizen`).
CLEARANCE = re.compile(r"(active|current|existing|must (have|hold|possess|obtain|be able to obtain)|ability to obtain|eligib\w+ (to obtain|for)|required to (obtain|hold)|hold an?|obtain and maintain)[^.]{0,60}\b(security clearance|clearance|TS/SCI|top secret|secret clearance)"
                       r"|\b(security clearance|TS/SCI|top secret|secret clearance)\b[^.]{0,80}\b(required|must|necessary)", re.I)
_CITIZEN = re.compile(
    r"(?:must|shall|required to|need to|requires?|requirement|only|open to|limited to|restricted to|eligible|candidates? (?:must|should))"
    r"[^.;\n]{0,60}?\b(?:u\.?\s?s\.?\s?citizen(?:s|ship)?|united states citizen(?:s|ship)?|american citizen\w*|citizens? of the united states|"
    r"u\.?\s?s\.? persons?|us persons?|lawful permanent residen\w*|permanent residen\w*|green card)"
    r"|\b(?:u\.?\s?s\.?\s?citizen(?:ship)?|united states citizen(?:ship)?|u\.?\s?s\.? person)\b[^.;\n]{0,40}?\b(?:is |are )?(?:required|only|"
    r"a (?:requirement|must)|mandatory|needed)"
    r"|\bitar\b[^.;\n]{0,80}\b(?:requires?|required|must|eligib|u\.?s\.? person|citizen)", re.I)
_CITIZEN_NOT = re.compile(r"regard(?:less)? (?:to|of)|without regard|protected|discriminat|equal opportunity|national origin|"
                          r"e-?verify|i-9|form i|employment eligibility verification|not required|is not a requirement", re.I)
_SP_WORDS = r"(?:any |the |company |employer |employment[- ]based |immigration |visa |employment |work |future |current |now |or |and |h-?1b )*"
_NO_SPONSOR = re.compile(
    r"(?:will not|won'?t|unable to|not able to|cannot|can ?not|can'?t|does not|do not|doesn'?t|don'?t|is not able to|are not able to|"
    r"no longer|not (?:currently )?(?:in a position to|offering|providing|available to))\s+(?:be\s+)?(?:able to\s+)?"
    r"(?:provide |offer |support |consider |pursue |accept |sponsor )?" + _SP_WORDS + r"(?:sponsor\w*|h-?1b)"
    r"|without (?:the )?(?:need (?:for|of)|needing|requiring|requirement (?:for|of)|necessity (?:for|of))?\s*" + _SP_WORDS + r"sponsorship"
    r"|sponsorship[^.;\n]{0,50}?\b(?:is |are |will be )?(?:not|n'?t) (?:be )?(?:available|provided|offered|supported|possible|considered)"
    r"|sponsorship (?:now or in the future|currently or in the future|now or at any (?:point|time) in the future)"
    r"|\bno\b[^.;\n]{0,80}?\b(?:visa|immigration|employment[- ]based|work) sponsorship"
    r"|not eligible for (?:[\w-]+ ){0,3}?sponsorship"
    r"|(?:not|n'?t) (?:require|need) (?:[\w-]+ ){0,3}?sponsorship", re.I)
_SPONSOR_OK = re.compile(r"(?<!not )(?<!n't )\b(?:will|can|able to|happy to|glad to) sponsor|sponsorship (?:is |may be )?available|discriminat", re.I)


def _flag(rx, text, not_rx=None):
    for m in rx.finditer(text or ""):
        around = text[max(0, m.start() - 80):m.end() + 40]
        if not_rx and not_rx.search(around):
            continue
        return True
    return False


def clearance(text):
    low = (text or "").lower()
    return ("clearance" in low or "secret" in low) and bool(CLEARANCE.search(text))


def citizen(text):
    """Limited to US citizens, US persons (ITAR/EAR) or permanent residents; equal-opportunity boilerplate is ignored."""
    low = (text or "").lower()
    if not any(w in low for w in ("citizen", "person", "permanent resid", "green card", "itar")):
        return False
    return _flag(_CITIZEN, text, _CITIZEN_NOT)


def no_sponsor(text):
    """The posting says it will not sponsor a work visa now or later."""
    low = (text or "").lower()
    if "sponsor" not in low and "visa" not in low and "h1b" not in low and "h-1b" not in low:
        return False
    return _flag(_NO_SPONSOR, text, _SPONSOR_OK)


# Positive evidence is per opening. Keep student work and sponsorship independent:
# e.g. "CPT/OPT is accepted. Visa sponsorship is unavailable."
_STUDENT = r"(?:STEM[- ]OPT|(?:pre|post)[- ](?:completion )?OPT|OPT|CPT|(?:optional|curricular) practical training|international students?)"
_STUDENTS = _STUDENT + r"(?:\s*(?:/|,|&|and|or)\s*" + _STUDENT + r")*"
_WELCOME = re.compile(
    r"\b(?:we (?:also )?(?:welcome|accept|consider|support)|open to (?:accepting )?|will accept|can accept)\s*"
    r"(?:(?:students|applicants|candidates|who are|eligible|with|under|on|using|for|valid|F-?1|visa)\s+){0,7}"
    r"(?P<before>" + _STUDENTS + r")\b"
    r"|\b(?P<after>" + _STUDENTS + r")\b(?: (?:applicants|candidates|students|holders|extension|work authorization))?"
    r"\s*(?:are |is )?(?:welcome(?:d)?|accepted|permitted|allowed|eligible to apply|encouraged to apply|invited to apply)\b", re.I)
_SPONSORS = re.compile(
    r"\b(?:we (?:do |can |will |also )?(?:offer|provide|support) (?:employment[- ]based |work |h-?1b )?visa sponsorship"
    r"|we (?:do |can |will |also )?sponsor (?:work |employment |h-?1b )?visas?"
    r"|(?:we are|we're) happy to sponsor international candidates"
    r"|(?:visa|h-?1b) sponsorship\s*:?\s*(?:is |may be |can be |will be )?(?:available|provided|offered|yes))\b"
    r"(?!\s*[:–-]?\s*(?:no\b|only outside|outside|except|excluding|for non[- ]us))", re.I)
_NEGATIVE = re.compile(r"\b(?:no|not|cannot|can't|unable to|without|won't|never|don't|doesn't|isn't|aren't|ineligible|excluding)\b", re.I)
# Named employers with defense programs, including mixed commercial employers.
# Avoid broad matches such as legal defense, wildfire defense or a clearance alone.
_DEFENSE = re.compile(
    r"\b(?:anduril industries|shield ai|saronic|saildrone|skydio|vannevar|swarm aero|neros technologies|hermeus|"
    r"castelion|epirus|palantir technologies|govini|lockheed martin|northrop grumman|raytheon|rtx|bae systems|"
    r"general dynamics|l3harris|leidos|booz allen|huntington ingalls|saic|caci|mantech|peraton|kratos defense|"
    r"mit lincoln laboratory|johns hopkins applied physics laboratory|llnl|lawrence livermore|sandia national|"
    r"los alamos national|the aerospace corporation|defensewerx|defense unicorns|agile defense|chariot defense|"
    r"strategic defense solutions|artis defense|deterrence defense|quest defense|sphinx defense|riveter defense|"
    r"singularity defense|national center for defense manufacturing|absi aerospace|morse corp|scout ai|"
    r"echodyne|trellisware|nextgen federal systems|cryptic vector|steerbridge|fantom corporation|"
    r"austin sensing company|resurgent industries|worldscape technology|astronics|acron aviation|pendar technologies|"
    r"accenture federal services|aerovironment|true anomaly|applied intuition defense|bluehalo|us defense)\b", re.I)
_DEFENSE_TITLE = re.compile(r"\b(?:department of defense|dod|defense (?:tech|programs?|systems?|sector)|aerospace (?:and|&) defense)\b", re.I)


# Match only affirmative clauses, never a bare acronym. Keep the matched condition
# short and attached to the posting so a client can show why it was selected.
_STUDENT_ROUTES = re.compile(
    r"\b(?:F-?1 students are eligible if they are using (?:curricular practical training|CPT)"
    r"|including (?:eligible )?F-?1 students (?:using (?:CPT, )?OPT(?: or STEM(?: OPT)?)?"
    r"|who obtain appropriate CPT or OPT authorization,? may be considered)"
    r"|applicants should use CPT(?: and must submit official verification of eligibility within \d+ days)?"
    r"|(?:students on an? F-?1 visa with )?CPT(?: work authorization)? (?:may|can) be accommodated"
    r"|F-?1 visa on CPT accepted only for master'?s-level students"
    r"|authorized to work through F-?1 curricular practical training \(CPT\) approved by their school"
    r"|work authorization \(including approved CPT"
    r"|(?:including through|international students authorized to work under|F-?1 student visa with) CPT or OPT"
    r"|(?:ability to use|can support H-?1B transfers and|consider those on a temporary visa, such as an) OPT"
    r"|eligible to work in the U[.]S[.] under optional practical training"
    r"|may be eligible to work in the U[.]S[.] during the OPT"
    r"|(?:able to obtain CPT \(curricular practical training\) approval|offer competitive pay and support CPT)"
    r"|(?:happy to )?sponsor international candidates \(e[.]g[.],? STEM OPT, OPT"
    r"|international students: eligible if enrolled at an [^.]{1,65} and authorized to work in the United States"
    r"|international students must have all visas and employment authorizations before the start of the internship"
    r"|for F visa students accepted [^.]{1,60}, CPT work authorization issued through .{1,95}? or OPT"
    r"|ability to obtain J-1/F-1 visa)\b", re.I)
_DENIED = re.compile(
    r"\b(?:not eligible for|ineligible for|do not accept|does not accept|not considering|unable to (?:accept|support|consider)"
    r"|not available to individuals working under|do(?:es)? not (?:participate in|support)) (?:F-?1 )?"
    r"(?P<denied>" + _STUDENTS + r")\b|\b(?P<subject>" + _STUDENTS + r")\b"
    r"(?: (?:applicants|holders|students|candidates))? (?:are |is )?(?:not (?:eligible|accepted|allowed|supported)|ineligible)\b", re.I)
_MS_EXCEPTION = re.compile(r"or be an MS student with work authorization \(F-?1 Visa on CPT accepted only for masters-level students\)", re.I)


def student_terms(s):
    for term in re.findall(_STUDENT, s, re.I):
        t = term.lower()
        if t.startswith("international"):
            yield "international students"
        elif t.startswith("stem"):
            yield "STEM OPT"
        elif t in ("cpt", "curricular practical training"):
            yield "CPT"
        elif t.startswith("pre-"):
            yield "pre-completion OPT"
        elif t.startswith("post-"):
            yield "post-completion OPT"
        else:
            yield "OPT"


@lru_cache(maxsize=1)
def sponsor_history():
    path = Path(__file__).with_name("h1b-fy2026.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def access(row, known):
    """Fields recomputed even on cached postings. An absent flag means unknown."""
    out = {}
    if (row.get("company") in {"Orbis", "Integrate"} or _DEFENSE.search(row.get("company") or "")
            or _DEFENSE_TITLE.search(row.get("title") or "")):
        out["defense"] = True
    history = sponsor_history().get(row.get("company"))
    if history:
        out["h1b_history"] = {"employer": history[0], "cases": history[1], "period": "FY2026"}
    raw = "\n".join(filter(None, (row.get("basic"), row.get("preferred"), row.get("description"))))
    low = raw.lower()
    student = "cpt" in low or "OPT" in raw or "international student" in low or "practical training" in low or "f-1 visa" in low
    sponsor = "sponsor" in low and ("visa" in low or "h1b" in low or "h-1b" in low)
    if not (student or sponsor):
        return out
    text = re.sub(r"\s+", " ", raw.replace("’", "'"))
    exception = bool(known.get("citizen") and _MS_EXCEPTION.search(text) and not known.get("clearance"))
    blocked = known.get("clearance") or (known.get("citizen") and not exception)
    if exception:
        out["citizen"] = False  # explicitly has an alternative route
    def positive(m):
        prefix = re.split(r"[.!?;:]", text[max(0, m.start()-75):m.start()])[-1]
        if prefix.lower().endswith(", or who will be ") and m[0].lower().startswith("authorized to work through"):
            prefix = ""
        if prefix.endswith("(") and re.match(r"students on an? F-?1 visa with CPT", m[0], re.I):
            prefix = ""
        return not _NEGATIVE.search(prefix) and not re.match(r"\s*(?:\?|only for non-US)", text[m.end():], re.I)
    if sponsor:
        if re.search(r"\b(?:visa sponsorship (?:and relocation )?is unavailable|visa sponsorship available\s*:?\s*no\b|"
                     r"(?:do not|will not|cannot|unable to) sponsor (?:new |work )?visas?\b)", text, re.I):
            out["no_sponsor"] = True
        def sponsor_offer(m):
            tail = text[m.end():m.end()+80]
            return positive(m) and not re.match(
                r"\s*(?:transfers?\b|(?:for |in |to |only in |only for )(?:transfers? only|germany|the uk|canada|"
                r"europe|london|australia|full.time positions|full.time roles)|\(transfers? only)", tail, re.I)
        if not (blocked or known.get("no_sponsor") or out.get("no_sponsor")) and any(sponsor_offer(m) for m in _SPONSORS.finditer(text)):
            out["visa_sponsorship"] = True
    if student:
        accepted = set()
        denied = {t for m in _DENIED.finditer(text) for t in student_terms(m["denied"] or m["subject"])}
        if denied:
            out["student_excluded"] = sorted(denied)
        if blocked:
            return out
        for m in _WELCOME.finditer(text):
            if not positive(m) or re.match(r"[- ]out\b| (?:codes?|coding|billing|certification)\b", text[m.end():], re.I):
                continue
            if m["before"] and m["before"].lower().startswith("international student") and "support" in m[0].lower():
                continue
            accepted.update(student_terms(m["before"] or m["after"]))
        for m in _STUDENT_ROUTES.finditer(text):
            if not positive(m) or re.match(r" (?:not|are not|is not|will not)\b", text[m.end():], re.I):
                continue
            terms = set(student_terms(m[0])) or {"international students"}
            accepted.update(terms)
            out["student_condition"] = m[0].rstrip(",") + (")" if m[0].count("(") > m[0].count(")") else "")
        accepted -= denied
        if "OPT" in denied:
            accepted -= {"pre-completion OPT", "post-completion OPT"}
        if accepted:
            out["student_work"] = sorted(accepted)
        else:
            out.pop("student_condition", None)
    return out


def student_status(r):
    if r.get("student_work"):
        return "conditional" if r.get("student_condition") else "accepted"
    return "restricted" if r.get("student_excluded") or r.get("citizen") or r.get("clearance") else "unknown"


def access_labels(r):
    labels = ["defense-linked"] if r.get("defense") else []
    if r.get("student_work"):
        labels.append(("conditional " if r.get("student_condition") else "welcomes ") + " / ".join(r["student_work"]))
    if r.get("student_excluded"):
        labels.append("excludes " + " / ".join(r["student_excluded"]))
    if r.get("h1b_history"):
        history = r["h1b_history"]
        labels.append(f"{history['period']} H-1B LCAs ({history['cases']:,})")
    if r.get("visa_sponsorship"):
        labels.append("visa sponsorship possible")
    return labels


# --- pay, deadline, gpa, term, remote ------------------------------------------------------------------------------

_NUM = r"(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s?([kK])?(?![\d,])"
_PAY = re.compile(r"(?:\$|\bUSD\s?|\bUS\$\s?)\s?" + _NUM + r"(?:\s*(?:-|–|—|to|and)\s*(?:\$|USD\s?)?\s?" + _NUM + r")?"
                  r"(?:\s*(?:USD|US dollars|dollars))?(?:\s*(?:/|per|an|a)\s*(hour|hr|year|yr|annum|month|mo|week|wk)\b|\s+(hourly|annually|yearly|annual|monthly|weekly)\b)?",
                  re.I)
_PAY_CONTEXT = re.compile(r"salary|\bpay\b|compensation|wage|\bbase\b|\brate\b|range|stipend|earn|hourly|annual|\bote\b|\bcomp\b", re.I)
_NOT_PAY = re.compile(r"bonus|sign[- ]?on|signing|relocat|housing|tuition|reimburs|allowance|referral|401|match|equity|stock|raised|funding|"
                      r"revenue|valuation|assets|donat|insurance|wellness|gym|commut|meal|lunch|budget|credit|discount|\bfee|cost|price|spend|grant", re.I)
_NOT_PAY_AFTER = re.compile(r"^\s*(?:[\w-]+\s+){0,2}?(?:credit|subsidy|reimbursement|allowance|stipend (?:for|toward)|toward|towards|"
                            r"for waiving|signing|sign[- ]on|relocation|bonus|match|budget|in (?:equity|stock))\b", re.I)
_UNIT = {"hour": "hour", "hr": "hour", "hourly": "hour", "year": "year", "yr": "year", "annum": "year", "annually": "year", "yearly": "year",
         "annual": "year", "month": "month", "mo": "month", "monthly": "month", "week": "week", "wk": "week", "weekly": "week"}
_SANE = {"hour": (7, 500), "year": (15000, 2000000), "month": (500, 30000), "week": (200, 10000)}


def _amount(whole, frac, k):
    return (float(whole.replace(",", "") + (frac or ""))) * (1000 if k else 1)


def pay(text):
    """Pay as posted: [low, high, unit] (unit hour/year/month/week), or None. Several ranges in one unit (pay zones) give
    the overall min and max. Bonuses, relocation, funding rounds and other dollar amounts are skipped."""
    found = []
    for m in _PAY.finditer(text or ""):
        before, after = text[max(0, m.start() - 120):m.start()], text[m.end():m.end() + 20]
        if re.match(r"\s*(?:million|billion|trillion|m\b|mm\b|bn?\b|\+)", after, re.I) or _NOT_PAY.search(before[-60:]) \
                or _NOT_PAY_AFTER.search(text[m.end():m.end() + 60]):  # "$500 per month credit for waiving medical"
            continue
        lo = _amount(*m.group(1, 2, 3))
        hi = _amount(*m.group(4, 5, 6)) if m.group(4) else lo
        if m.group(4) and m.group(3) and not m.group(6) and hi < 1000:
            hi *= 1000  # "$120k-150"
        unit = _UNIT.get((m.group(7) or m.group(8) or "").lower())
        if not unit:
            if not _PAY_CONTEXT.search(before):
                continue
            unit = "hour" if hi < 300 else "year" if lo >= 15000 else None
            if not unit:
                continue
        lo_ok, hi_ok = _SANE[unit]
        if not (lo_ok <= lo <= hi <= hi_ok):
            continue
        found.append((unit, lo, hi))
    if not found:
        return None
    unit = found[0][0]
    lo, hi = min(f[1] for f in found if f[0] == unit), max(f[2] for f in found if f[0] == unit)
    num = lambda x: int(x) if x == int(x) else round(x, 2)
    return [num(lo), num(hi), unit]


def pay_text(p):
    """[62000, 78000, "year"] -> "$62,000 to $78,000"; [45, 45, "hour"] -> "$45/hour"."""
    if not p:
        return ""
    lo, hi, unit = p
    money = lambda x: f"${x:,.2f}" if x != int(x) else f"${int(x):,}"
    span = money(lo) if lo == hi else f"{money(lo)} to {money(hi)}"
    return span if unit == "year" else f"{span}/{unit}"


def yearly(p):
    """Rough yearly equivalent of a pay triple, for --min-pay (2,080 hours a year)."""
    if not p:
        return None
    return p[1] * {"hour": 2080, "week": 52, "month": 12, "year": 1}[p[2]]


_MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
_DATE = rf"({_MON})\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(20\d\d)|(\d{{1,2}})/(\d{{1,2}})/(20\d\d)|(20\d\d)-(\d\d)-(\d\d)|(\d{{1,2}})\s+({_MON}),?\s+(20\d\d)"
_DEADLINE = re.compile(r"(?:deadline|apply (?:by|before|no later than)|applications? (?:are |is |will be )?(?:due|close[sd]?|closing|"
                       r"must be (?:received|submitted)|(?:will be )?accepted (?:at least )?(?:until|through)|open (?:until|through))|closing date|close date|"
                       r"postings? (?:end|close)s?(?: date)?|end date for applications|accepting applications (?:until|through)|"
                       r"application (?:period|window) (?:closure|closes?|ends?)(?: date)?(?: is)?|"
                       r"accepted (?:at least )?(?:until|through)|"
                       r"submit (?:your |an )?applications? by|no later than)[^.]{0,40}?(?:" + _DATE + ")", re.I)


def deadline(text):
    """The application deadline the text states, as YYYY-MM-DD, or None."""
    low = (text or "").lower()
    if not any(w in low for w in ("deadline", "apply", "application", "clos", "no later", "end date", "submit", "accepted", "posting")):
        return None
    m = _DEADLINE.search(text)
    if not m:
        return None
    g = m.groups()
    try:
        if g[0]:
            d = date(int(g[2]), _MONTHS[g[0][:3].lower()], int(g[1]))
        elif g[3]:
            d = date(int(g[5]), int(g[3]), int(g[4]))
        elif g[6]:
            d = date(int(g[6]), int(g[7]), int(g[8]))
        else:
            d = date(int(g[11]), _MONTHS[g[10][:3].lower()], int(g[9]))
    except ValueError:
        return None
    return d.isoformat()


_GPA = re.compile(r"(?:\bgpa\b|grade point average)[^.;\n]{0,40}?\b([1-3]\.\d{1,2}|4\.0)\b|\b([1-3]\.\d{1,2})\s*(?:/\s*4\.0\s*)?(?:or (?:higher|above|better)\s*)?"
                  r"(?:cumulative |overall |minimum )?(?:\bgpa\b|grade point)", re.I)


def gpa(text):
    """A minimum GPA the text states ("3.0"), or None."""
    low = (text or "").lower()
    if "gpa" not in low and "grade point" not in low:
        return None
    m = _GPA.search(text)
    return (m.group(1) or m.group(2)) if m else None


_TERM = re.compile(r"\b(summer|fall|autumn|spring|winter)\s*(?:semester |term |quarter |session )?['’]?(20\d\d|\d\d)\b"
                   r"|\b(20\d\d)\s*[-–]?\s*(summer|fall|autumn|spring|winter)\b", re.I)
_SEASON = re.compile(r"\b(summer|fall|autumn|spring|winter)\b", re.I)


def term(row):
    """The internship or co-op term, "Summer 2027" ("2027 Summer" too), from the title, else the first one the description
    names. A title that names only a season ("Fall Co-op") gives "Fall"."""
    for text in (row.get("title"), row.get("description")):
        m = _TERM.search(text or "")
        if m:
            season = (m.group(1) or m.group(4)).lower().replace("autumn", "fall").title()
            yr = m.group(2) or m.group(3)
            return f"{season} {yr if len(yr) == 4 else '20' + yr}"
    m = _SEASON.search(row.get("title") or "")
    return m.group(1).lower().replace("autumn", "fall").title() if m else None


_REMOTE = re.compile(r"\b(?:remote|work from home|wfh|telecommut\w*|virtual|anywhere in the (?:us|united states))\b", re.I)
_HYBRID = re.compile(r"\bhybrid\b", re.I)
_REMOTE_DESC = re.compile(r"\b(?:this (?:is a |role is |position is )(?:fully |100% )?remote|(?:fully|100%) remote (?:role|position|opportunity)|"
                          r"remote[- ]first|can be (?:performed|done|worked) remotely|(?<!not )(?<!n't )open to remote|remote (?:within|in) the (?:us|united states))\b", re.I)
_HYBRID_DESC = re.compile(r"\b(?:this (?:is a |role is |position is )hybrid|hybrid (?:role|position|schedule|work model|work arrangement)|"
                          r"\d days? (?:a|per) week (?:in|at) (?:the|our) (?:office|site))\b", re.I)
_ONSITE_DESC = re.compile(r"\b(?:this (?:is an? |role is |position is )(?:fully )?(?:on-?site|in[- ](?:office|person))|"
                          r"(?:fully|100%) (?:on-?site|in[- ]office|in[- ]person)|on-?site (?:role|position)|must (?:work|be) on-?site|"
                          r"not (?:open to |eligible for |available for |a )?remote|no remote|(?:is|are) not remote)\b", re.I)


def remote(row):
    """remote / hybrid / onsite from the location and title, then from clear sentences in the description; "" when unsaid."""
    head = f"{row.get('location') or ''} {row.get('title') or ''}"
    if _HYBRID.search(head):
        return "hybrid"
    if _REMOTE.search(head):
        return "remote"
    desc = row.get("description") or ""
    if _REMOTE_DESC.search(desc):
        return "remote"
    if _HYBRID_DESC.search(desc):
        return "hybrid"
    if _ONSITE_DESC.search(desc):
        return "onsite"
    return ""


# --- places ----------------------------------------------------------------------------------------------------------

STATES = {"AL": "alabama", "AK": "alaska", "AZ": "arizona", "AR": "arkansas", "CA": "california", "CO": "colorado", "CT": "connecticut",
          "DE": "delaware", "FL": "florida", "GA": "georgia", "HI": "hawaii", "ID": "idaho", "IL": "illinois", "IN": "indiana", "IA": "iowa",
          "KS": "kansas", "KY": "kentucky", "LA": "louisiana", "ME": "maine", "MD": "maryland", "MA": "massachusetts", "MI": "michigan",
          "MN": "minnesota", "MS": "mississippi", "MO": "missouri", "MT": "montana", "NE": "nebraska", "NV": "nevada", "NH": "new hampshire",
          "NJ": "new jersey", "NM": "new mexico", "NY": "new york", "NC": "north carolina", "ND": "north dakota", "OH": "ohio", "OK": "oklahoma",
          "OR": "oregon", "PA": "pennsylvania", "RI": "rhode island", "SC": "south carolina", "SD": "south dakota", "TN": "tennessee",
          "TX": "texas", "UT": "utah", "VT": "vermont", "VA": "virginia", "WA": "washington", "WV": "west virginia", "WI": "wisconsin",
          "WY": "wyoming", "DC": "district of columbia", "PR": "puerto rico"}
# Cities boards often list without a state. Ambiguous names (Portland, Cambridge, Arlington, Columbus) map to the larger one.
CITIES = {
    "CA": "san francisco|sunnyvale|santa clara|palo alto|mountain view|san jose|cupertino|menlo park|los angeles|san diego|irvine|oakland|"
          "berkeley|fremont|foster city|san mateo|redwood city|south san francisco|emeryville|hawthorne|el segundo|burlingame|santa monica|"
          "culver city|folsom|sacramento|pasadena|long beach|anaheim|santa ana|costa mesa|newport beach|torrance|carlsbad|milpitas|"
          "pleasanton|san ramon|livermore|walnut creek|san bruno|brisbane|santa barbara|goleta|riverside|ontario, ca|bay area|silicon valley|"
          "playa vista|venice, ca|thousand oaks|westlake village|camarillo|chatsworth|burbank|glendale, ca|van nuys|fullerton|orange, ca|"
          "lake forest|aliso viejo|mission viejo|san clemente|fresno|bakersfield|stockton|modesto|redlands|temecula|chula vista",
    "WA": "seattle|bellevue|redmond|kirkland|bothell|everett|tacoma|spokane|issaquah|renton|vancouver, wa|woodinville|tukwila",
    "NY": "new york|nyc|manhattan|brooklyn|queens|bronx|albany|rochester, ny|buffalo|ithaca|syracuse|white plains|yonkers|long island|"
          "armonk|yorktown heights|poughkeepsie|east fishkill|tarrytown",
    "MA": "boston|cambridge, ma|waltham|burlington, ma|lexington, ma|somerville|north reading|framingham|marlborough|andover|wilmington, ma|"
          "bedford, ma|woburn|quincy|newton|chelmsford|lowell|worcester|natick|needham|cambridge",
    "IL": "chicago|evanston|naperville|schaumburg|oak brook|deerfield|northbrook|lake forest, il|peoria|champaign|urbana|mossville|moline",
    "CO": "denver|boulder|colorado springs|aurora, co|fort collins|broomfield|louisville, co|englewood, co|golden|littleton|lakewood, co|centennial",
    "GA": "atlanta|alpharetta|marietta|savannah|duluth, ga|norcross|sandy springs",
    "PA": "pittsburgh|philadelphia|king of prussia|harrisburg|allentown|malvern|conshohocken|wayne, pa|state college",
    "NC": "raleigh|durham|charlotte|cary|research triangle|chapel hill|morrisville|greensboro|winston-salem",
    "AZ": "phoenix|tempe|chandler|scottsdale|mesa|tucson|gilbert|glendale, az",
    "UT": "salt lake|lehi|provo|draper|ogden|sandy, ut|south jordan|orem",
    "VA": "reston|mclean|tysons|arlington, va|herndon|chantilly|richmond|alexandria|fairfax|sterling|vienna, va|norfolk|virginia beach|"
          "charlottesville|dulles|ashburn|leesburg|falls church",
    "FL": "miami|boca raton|orlando|tampa|jacksonville|fort lauderdale|st. petersburg|melbourne, fl|cape canaveral|tallahassee|gainesville|"
          "west palm beach|sarasota|kennedy space center",
    "MN": "minneapolis|st. paul|saint paul|rochester, mn|eden prairie|bloomington, mn|plymouth, mn|eagan",
    "MI": "detroit|ann arbor|dearborn|grand rapids|troy, mi|warren, mi|lansing|novi|southfield|auburn hills",
    "OH": "columbus|cleveland|cincinnati|dayton|akron|toledo|dublin, oh|mason, oh",
    "OR": "portland|hillsboro|beaverton|eugene|salem, or|bend",
    "TN": "nashville|memphis|knoxville|chattanooga|franklin, tn|oak ridge",
    "MD": "baltimore|bethesda|rockville|columbia, md|annapolis|gaithersburg|silver spring|laurel, md|greenbelt|college park",
    "WI": "madison|milwaukee|green bay|waukesha",
    "MO": "st. louis|saint louis|kansas city|springfield, mo",
    "NV": "las vegas|reno|henderson",
    "NJ": "newark|jersey city|princeton|hoboken|edison|parsippany|morristown|holmdel",
    "DC": "washington, dc|washington dc|washington, d.c.",
    "IN": "indianapolis|carmel, in|fort wayne|west lafayette|bloomington, in",
    "CT": "hartford|stamford|new haven|greenwich|norwalk",
    "LA": "new orleans|baton rouge|lafayette, la|shreveport",
    "AL": "huntsville|birmingham|montgomery|mobile, al",
    "KY": "louisville|lexington, ky",
    "OK": "oklahoma city|tulsa",
    "NM": "albuquerque|santa fe|los alamos|las cruces",
    "SC": "charleston, sc|greenville, sc|columbia, sc",
    "NE": "omaha|lincoln, ne",
    "KS": "wichita|overland park|lawrence, ks",
    "IA": "des moines|cedar rapids|iowa city",
    "ID": "boise|idaho falls",
    "HI": "honolulu",
    "AK": "anchorage",
    "RI": "providence",
    "NH": "nashua|manchester, nh",
    "DE": "wilmington, de",
    "AR": "little rock|bentonville|fayetteville, ar",
    "MS": "jackson, ms",
    "WV": "charleston, wv|morgantown",
}
CITIES["TX"] = ("austin|houston|dallas|san antonio|fort worth|el paso|plano|irving|frisco|the woodlands|sugar land|katy|round rock|"
                "college station|corpus christi|lubbock|mckinney|denton|richardson|pearland|conroe|galveston|waco|amarillo|mcallen|laredo|"
                "killeen|carrollton|lewisville|grapevine|southlake|baytown|league city|arlington, tx|allen, tx|addison|tomball|humble|"
                "brownsville|cedar park|georgetown, tx|san marcos|pflugerville|temple, tx|tyler|longview|midland|odessa|beaumont|abilene|"
                "spring, tx|cypress, tx|pasadena, tx|stafford, tx|webster, tx|clear lake|bastrop|kyle|leander|mansfield, tx|garland|mesquite|"
                "coppell|flower mound|westlake, tx|fort hood|lackland|deer park|la porte|freeport|texas city|nacogdoches|san angelo|wichita falls|harlingen|edinburg")
_CITY_RX = {st: re.compile(r"\b(?:" + "|".join(re.escape(c).replace(r"\ ", " ") for c in cities.split("|")) + r")\b", re.I)
            for st, cities in CITIES.items()}
_NAME_RX = re.compile(r"\b(" + "|".join(sorted((n for n in STATES.values()), key=len, reverse=True)) + r")\b", re.I)
_BY_NAME = {v: k for k, v in STATES.items()}
_CODE_RX = re.compile(r"(?:^|[,(/|;•\-–]\s*|\b(?:US|USA|United States)[\s,\-]+)(" + "|".join(STATES) + r")(?=\s*(?:$|[,)/|;•\-–]|\d{5}|\s+\d|\s+(?:US|USA|United States)\b))")


def states(location):
    """US state codes a free-text location names: "Austin, TX" -> ["TX"]; "US, CA, Cupertino; Seattle" -> ["CA", "WA"].
    Uses codes after a comma or dash, full state names, and a list of well-known cities (Washington the state vs DC handled)."""
    loc = location or ""
    found = []
    def add(code):
        if code not in found:
            found.append(code)
    for m in _CODE_RX.finditer(loc):
        add(m.group(1))
    low = loc.lower()
    for m in _NAME_RX.finditer(low):
        name = m.group(1).lower()
        if name == "washington" and re.search(r"washington,?\s*(?:d\.?c\.?|district)", low):
            continue
        if name == "new york" and "NY" in found:
            continue
        add(_BY_NAME[name])
    for seg in re.split(r"[;|•\n]|\s/\s", loc):  # a city only fills in a place that names no state: "Columbus, GA" is not OH
        if _CODE_RX.search(seg) or _NAME_RX.search(seg.lower()):
            continue
        for st, rx in _CITY_RX.items():
            if st not in found and rx.search(seg):
                add(st)
    return found


# --- job families ----------------------------------------------------------------------------------------------------

FAMILIES = [  # (key, label, title regex); the first match wins, so the order matters
    ("software", "Software engineering", r"software|\bswe\b|\bsde\b|developer|programmer|full[- ]?stack|front[- ]?end|back[- ]?end|web (?:engineer|dev)|"
                 r"mobile (?:engineer|dev)|\bios\b|android|devops|dev ops|\bsre\b|site reliability|platform engineer|infrastructure engineer|"
                 r"cloud engineer|systems engineer.*(?:software|linux|cloud)|distributed systems|compiler|kernel|security engineer|"
                 r"application security|cyber ?security|penetration|\bqa\b|test automation|automation engineer|quality assurance|"
                 r"forward deployed|solutions? engineer|member of technical staff|\bmts\b|engineer, (?:backend|frontend|infrastructure|product)|"
                 r"product engineer|game (?:engineer|programmer)|graphics engineer|database (?:engineer|administrator)|network engineer|"
                 r"it (?:engineer|specialist|support|analyst)|systems administrator|sysadmin"),
    ("data", "Data, ML and AI", r"data scien|data engineer|data analy|machine learning|\bml\b|\bai\b|artificial intelligence|deep learning|"
             r"research scientist|applied scientist|research engineer|analytics|business intelligence|\bbi\b|statistic|quantitative|\bquant\b|"
             r"\bnlp\b|computer vision|perception|data (?:architect|platform|infrastructure)|modeling|econometric|bioinformatic|"
             r"computational"),
    ("hardware", "Hardware, chips and embedded", r"hardware|electrical|electronic|\basic\b|\bfpga\b|\brtl\b|verification|silicon|\bsoc\b|chip|"
                 r"analog|digital design|circuit|layout|semiconductor|firmware|embedded|\bpcb\b|\brf\b|signal integrity|power (?:electronics|engineer)|"
                 r"photonic|optical|\bdft\b|physical design|mixed[- ]signal|validation engineer|test engineer|product engineer|process engineer|"
                 r"yield|lithograph|wafer|packaging engineer|device engineer|antenna|microwave|dsp\b|controls? engineer|instrumentation"),
    ("mechanical", "Mechanical, aerospace and manufacturing", r"mechanical|aerospace|aeronautic|propulsion|structures?|thermal|fluids|\bcfd\b|"
                   r"\bgnc\b|guidance|avionics|flight|spacecraft|launch|manufacturing|industrial engineer|robotics|mechatronic|automotive|"
                   r"vehicle|materials|metallurg|welding|composites|quality engineer|reliability engineer|design engineer|\bcad\b|tooling|"
                   r"production engineer|systems engineer|integration engineer|hvac|energy engineer|nuclear|petroleum|reservoir|drilling|"
                   r"mining|pipeline|facilities engineer|plant engineer"),
    ("civil", "Civil, construction and environmental", r"civil|structural|construction|geotechnical|transportation engineer|traffic|"
              r"environmental (?:engineer|scientist|specialist)|water resources|surveyor|estimator|project engineer|field engineer|"
              r"architect(?!ure)|urban planner|land development"),
    ("science", "Science and research", r"chemist|chemical engineer|biolog|biochem|biomedical|bioengineer|biotech|molecular|genetic|genomic|"
                r"laborator|\blab\b|scientist|research (?:associate|assistant|technician|fellow)|postdoc|physicist|geolog|geophysic|"
                r"microbiolog|immunolog|pharmacolog|toxicolog|formulation|assay|clinical research"),
    ("healthcare", "Healthcare", r"nurse|nursing|\brn\b|\blpn\b|\bcna\b|physician|doctor|\bmd\b|surgeon|therap|pharmac|medical|clinical|clinic|"
                   r"patient|health|dental|dentist|hygienist|radiolog|sonograph|phlebotom|paramedic|\bemt\b|respiratory|anesthe|"
                   r"psychiatr|psycholog|counselor|social worker|dietitian|nutrition|optomet|veterinar|caregiver|behavior technician|"
                   r"medical assistant|care (?:coordinator|manager)|technologist"),
    ("finance", "Finance, accounting and banking", r"financ|accountant|accounting|audit|\btax\b|treasury|controller|investment|banking|banker|"
                r"\btrader\b|trading|portfolio|actuar|underwrit|credit|lending|loan|mortgage|wealth|asset management|equity research|"
                r"capital markets|valuation|fp&a|payroll|billing|bookkeep|insurance|claims"),
    ("product", "Product, program and project management", r"product manager|product owner|program manager|project manager|\btpm\b|"
                r"product management|program management|project management|scrum|agile coach|product lead|product operations"),
    ("business", "Business, consulting and operations", r"consult|strategy|business analyst|business (?:operations|development)|operations|"
                 r"supply chain|procurement|purchasing|buyer|sourcing|logistics|planner|planning|analyst|associate|management trainee|"
                 r"rotational|leadership development|administrat|coordinator|assistant|office|executive"),
    ("sales", "Sales, marketing and communications", r"sales|account (?:executive|manager|representative)|business development|\bsdr\b|\bbdr\b|"
              r"marketing|brand|communications|public relations|\bpr\b|content|social media|\bseo\b|growth|copywrit|writer|editor|"
              r"customer success|customer (?:service|support|experience)|support specialist|client|partnerships|merchandis|advertising"),
    ("design", "Design and creative", r"designer|\bux\b|\bui\b|user experience|user research|graphic|creative|art director|animator|"
               r"illustrat|video|photograph|motion|visual|industrial design|game design|producer"),
    ("people", "HR, legal and policy", r"recruit|talent|human resources|\bhr\b|people (?:partner|operations|team)|benefits|compensation analyst|"
               r"legal|counsel|attorney|paralegal|lawyer|compliance|policy|regulatory|government affairs|privacy|trust (?:and|&) safety"),
    ("education", "Education", r"teacher|teaching|instructor|tutor|professor|faculty|lecturer|educat|curriculum|academic|school|"
                  r"admissions|student (?:success|affairs|services)|librar"),
    ("trades", "Skilled trades, service and retail", r"technician|mechanic|electrician|plumb|welder|machinist|operator|driver|warehouse|"
               r"fulfillment|forklift|material handler|package handler|loader|retail|store|cashier|barista|cook|chef|food|server|"
               r"custodian|janitor|housekeep|security (?:officer|guard)|maintenance|installer|crew|laborer|production (?:worker|associate)|"
               r"assembl|delivery|courier|attendant|sales associate|team member"),
]
# Second pass for titles no family claimed: broader words, in this order ("Technology Intern", "Engineering Co-op").
FALLBACK = [
    ("data", r"\bdata\b|analytic|algorithm|quantum|\bresearch\b"),
    ("software", r"technolog|\bit\b|information|digital|cloud|computing|cyber|\bcdn\b|systems"),
    ("hardware", r"dram|nand|memory|\bcmp\b|etch|equipment|optic|device|module|silicon|semiconductor|packaging"),
    ("engineering", r"engineer|r&d|sustaining|simulation"),
    ("sales", r"writing|media|news"),
    ("business", r"mba|leader|business|management|manager|corporate|operations|program|events|engagement|strategy|"
                 r"risk|regulation|supervision|affairs|analyst|associate"),
    ("trades", r"apprentice|lineman|line ?worker|hourly"),
]
_FAMILY_RX = [(k, re.compile(rx, re.I)) for k, _, rx in FAMILIES]
_FALLBACK_RX = [(k, re.compile(rx, re.I)) for k, rx in FALLBACK]
FAMILY_LABELS = {k: label for k, label, _ in FAMILIES} | {"engineering": "Other engineering", "other": "Other"}


def family(row):
    """The job function the title points to (key from FAMILIES), else "other". Category is a fallback for vague titles."""
    texts = [" ".join(map(str, t)) if isinstance(t, list) else str(t or "") for t in (row.get("title"), row.get("category"))]
    for table in (_FAMILY_RX, _FALLBACK_RX):
        for text in texts:
            for key, rx in table:
                if text and rx.search(text):
                    return key
    return "other"


# --- excerpt ---------------------------------------------------------------------------------------------------------

_HEAD = re.compile(r"^\W*(?:basic |minimum |preferred |required |key |desired |additional |essential |critical |job |your )?(?:qualifications?|"
                   r"requirements?|eligibility|knowledge|what you(?:['’]ll| will)? (?:need|bring|have)|what we(?:['’]re| are) looking for|"
                   r"who you are|about you|you (?:have|bring|are|might|may be|should have|will need)|you(?:['’]ll| will) need|"
                   r"for this role,? you(?:['’]ll| will) need|here['’]?s what you(?:['’]ll)? need|(?:you|you['’]ll) (?:may|might|could|would) be a "
                   r"(?:good|great|strong) fit|strong candidates|(?:the )?ideal candidate|even better if|bonus points|"
                   r"it(?:['’]s| is| would be) (?:a )?(?:plus|bonus|nice)|we(?:['’]re| are) excited about you|must[- ]haves?|nice[- ]to[- ]haves?|"
                   r"preferred|required|education|experience|skills)\b", re.I)
_GATE = re.compile(r"bachelor|master'?s|ph\.?\s?d|doctora|degree|\bb\.?s\.?\b|\bm\.?s\.?\b|\d\+? years?|years? of|freshm[ae]n|sophomore|junior|"
                   r"senior standing|first[- ]year|second[- ]year|rising|class of|graduat|enrolled|pursuing|undergrad|\bgpa\b|citizen|permanent resident|"
                   r"clearance|authoriz|sponsor|visa|itar|export|u\.?s\.? persons?|on-?site|in[- ]office|in[- ]person|hybrid|remote|relocat|"
                   r"(?:summer|fall|autumn|spring|winter) 20\d\d|\bterm\b|semester|quarter|\d+ (?:weeks|months)|six months|"
                   r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* (?:\d{1,2},? )?20\d\d|start date|stipend|deadline|apply by|eligib|must be", re.I)
_FIT = re.compile(r"qualif|requir|prefer|experience|skill|proficien|knowledge|familiar|python|\bsql\b|\br\b|statistic|machine learning|model|"
                  r"research|data|you will|you'll|responsib|in this role|the role", re.I)
_ABOUT = re.compile(r"^\W*(?:about (?:us|the company|[A-Z][\w&.]*(?: [A-Z][\w&.]*)?)\W*$|company introduction|our (?:mission|values|story)|"
                    r"who we are|values\W*$|mission\W*$)", re.I)
_BOILER = re.compile(r"equal (?:employment )?opportunit|without regard|regardless of|protected (?:veteran|characteristic|class)|disabilit|"
                     r"accommodation|e-?verify|pay transparency|privacy (?:notice|policy)|benefits? (?:include|package)|401\(?k|paid time off|"
                     r"medical, dental|recruit\w* (?:agenc|fraud)|scam|background check|drug[- ]free|at-will|know your rights", re.I)
_WORK_HEAD = re.compile(r"^\W*(?:key |main |core |primary )?(?:responsibilities|duties|what you(?:['’]ll| will) (?:do|work on|be doing)|"
                        r"what you(?:['’]ll| will) do|the role|about the (?:role|job|team|position|opportunity)|your (?:role|impact|day)|"
                        r"day[- ]to[- ]day|in this role|job (?:summary|description)|position (?:summary|overview)|overview)\b", re.I)


_OTHER_HEAD = re.compile(r"^\W*(?:benefits?|perks|(?:our )?(?:benefits|perks) (?:and|&) (?:perks|benefits)|what we offer|what(?:['’]s| is) in it for you|"
                         r"why (?:join|work)|compensation|salary|pay (?:range|transparency)|our culture|life at|equal (?:employment )?opportunity|"
                         r"eeo|about us|who we are|our (?:mission|values|story)|how to apply|application process|additional information|"
                         r"physical (?:requirements|demands)|work environment|disclaimer|privacy)\b", re.I)
_GENERIC_HEAD = re.compile(r"^\W*(?:\w+ )?(?:education|experience|skills|knowledge|preferred|required)\b", re.I)
_PREPS = {"with", "in", "of", "for", "using", "to", "on", "from", "at", "as", "the", "a", "an", "is", "are", "be"}


def _is_heading(p):
    """A section heading ("Minimum qualifications:", "What you'll do"), not a content line that starts like one
    ("Experience with SolidWorks and ANSYS", "Required – 0 to 3 years")."""
    t = p.strip()
    if not (_HEAD.search(t) or _WORK_HEAD.search(t) or _OTHER_HEAD.search(t)) or len(t) >= 70 or re.search(r"\d", t):
        return False
    if t.endswith((":", "…", "...", "?")):
        return True
    words = re.findall(r"[\w'’]+", t.lower())
    if _GENERIC_HEAD.search(t):  # "Skills", "Education and Experience", not "Experience with SolidWorks"
        return len(words) <= 5 and not _PREPS & set(words)
    return len(words) <= (10 if _OTHER_HEAD.search(t) else 7)  # "Benefits available to all full-time employees (global)"


EXCERPT = 1800


def excerpt(row, limit=EXCERPT):
    """At most `limit` characters of the posting, picked for eligibility and fit: qualifications, degree, years, class standing,
    graduation window, citizenship or clearance, place and onsite. Lines keep their original order."""
    row = clean(row)
    head = []
    for label, key, cap in (("Basic qualifications", "basic", 1000), ("Preferred qualifications", "preferred", 350)):
        t = "; ".join(p for p in _pieces(re.sub(r"(?:^|\s)- ", "\n", row.get(key) or "")) if not _BOILER.search(p))
        if t:
            head.append(f"{label}: {t if len(t) <= cap else t[:cap - 1] + chr(0x2026)}")
    budget = limit - sum(len(h) + 1 for h in head)
    seen_in_head = re.sub(r"\W+", " ", " ".join(head)).lower()
    pieces = [p for p in _pieces(row.get("description")) if re.search(r"\w{2}", p)  # no empty bullets
              and not (len(p) > 30 and re.sub(r"\W+", " ", p).lower().strip() in seen_in_head)]  # already in the qualifications above
    scored, after_head, after_work, lead = [], 0, 0, 0
    section, heads, cur, other = {}, set(), None, set()  # line -> the heading it sits under ("Minimum qualifications", "Preferred...")
    for i, p in enumerate(pieces):
        if _is_heading(p):
            cur = i
            heads.add(i)
            if _OTHER_HEAD.search(p) and not _HEAD.search(p):
                other.add(i)
        section[i] = cur
        s = 0
        if section[i] in other:
            s -= 3  # benefits, culture, how to apply: not about whether they qualify
        if _HEAD.search(p):
            after_head, after_work = 10, 0
        elif _WORK_HEAD.search(p) and len(p) < 80:
            after_work, after_head = 5, 0
            s += 1
        elif after_head:
            after_head -= 1
            s += 1
        elif after_work:
            after_work -= 1
            s += 1
        s += 3 if _GATE.search(p) else 1 if _FIT.search(p) else 0
        if _BOILER.search(p) or _ABOUT.search(p):
            s -= 5
        elif lead < 3:
            lead += 1
            s += 1
        scored.append((s, i))
    keep = set()
    for s, i in sorted(scored, key=lambda x: (-x[0], x[1])):
        if s < 0 or budget <= 0:
            break
        if i in heads:
            continue  # a heading comes in with the first line kept from its section
        h = section.get(i)
        need = len(pieces[i]) + 1 + (len(pieces[h]) + 1 if h is not None and h not in keep else 0)
        if need <= budget:  # never a line without its heading: "Preferred qualifications" changes what it means
            keep.update({i} | ({h} if h is not None else set()))
            budget -= need
    return "\n".join(head + [pieces[i] for i in sorted(keep)])


# --- everything at once ----------------------------------------------------------------------------------------------

_ODD_SPACE = re.compile(r"[\u00a0\u2000-\u200b\u202f\u205f\u3000\ufeff]")


def clean(row):
    """The row with no-break and other unusual spaces made plain (Workday text is full of them; regexes expect " ")."""
    return {k: _ODD_SPACE.sub(" ", v) if isinstance(v, str) else v for k, v in row.items()}


def facts(row):
    """Every signal for one posting row ({title, location, category, description, basic, preferred, ...})."""
    row = clean(row)
    text = "\n".join(filter(None, (row.get("basic"), row.get("preferred"), row.get("description"))))
    yrs = years(row)
    lvl = level(row, yrs)
    return {
        "level": lvl,
        "years": yrs,
        "degree": degree(row),
        "clearance": clearance(text),
        "citizen": citizen(text),
        "no_sponsor": no_sponsor(text),
        "pay": pay(text),
        "term": term(row) if lvl in ("intern", "new-grad") or _TERM.search(row.get("title") or "") else None,
        "remote": remote(row),
        "states": states(row.get("location")),
        "family": family(row),
        "deadline": deadline(text),
        "gpa": gpa(text),
    }
