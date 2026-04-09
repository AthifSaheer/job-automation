"""
JD Filter Engine — checks job descriptions against user-defined conditions.

Each condition has:
  - field : what to check  ("jd" | "title" | "company")
  - mode  : "must_contain" | "must_not_contain" | "ai_check"
  - value : the keyword / phrase / AI instruction

For ai_check mode, we send the JD + instruction to Claude and expect YES/NO.
"""

import re
from typing import Optional


# ─── Built-in preset conditions (user can pick & toggle) ─────────────────────
PRESET_CONDITIONS = {
    "no_degree_required": {
        "label": "No degree requirement",
        "description": "Hide jobs that require B.Tech / B.E / MCA / degree",
        "mode": "must_not_contain",
        "field": "jd",
        "keywords": [
            r"\bb\.?tech\b", r"\bb\.?e\.?\b", r"\bbachelor", r"\bmca\b",
            r"\bm\.?sc\b", r"\bdegree required\b", r"\bdegree in\b",
            r"\bgraduate degree\b", r"\buniversity degree\b",
        ],
    },
    "no_bond": {
        "label": "No bond / service agreement",
        "description": "Hide jobs that mention bond, service agreement or lock-in",
        "mode": "must_not_contain",
        "field": "jd",
        "keywords": [
            r"\bbond\b", r"\bservice agreement\b", r"\block.?in\b",
            r"\bnotice period.*mandatory\b", r"\bcompulsory notice\b",
        ],
    },
    "remote_ok": {
        "label": "Remote / hybrid friendly",
        "description": "Show only jobs that mention remote or hybrid",
        "mode": "must_contain",
        "field": "jd",
        "keywords": [r"\bremote\b", r"\bhybrid\b", r"\bwork from home\b", r"\bwfh\b"],
    },
    "no_freshers_only": {
        "label": "Not freshers-only role",
        "description": "Hide roles explicitly for freshers / 0 years experience",
        "mode": "must_not_contain",
        "field": "jd",
        "keywords": [
            r"\bfreshers only\b", r"\bfresh graduates\b",
            r"\b0.?year\b", r"\bzero experience\b",
        ],
    },
    "no_contract": {
        "label": "No contract / C2H roles",
        "description": "Hide contract-to-hire or freelance-only roles",
        "mode": "must_not_contain",
        "field": "jd",
        "keywords": [
            r"\bcontract\b", r"\bc2h\b", r"\bfreelance\b",
            r"\btemporary position\b", r"\bshort.?term\b",
        ],
    },
    "salary_disclosed": {
        "label": "Salary mentioned in JD",
        "description": "Show only jobs that disclose salary / CTC",
        "mode": "must_contain",
        "field": "jd",
        "keywords": [
            r"\bctc\b", r"\blpa\b", r"\bsalary\b", r"\bpackage\b",
            r"\bcompensation\b", r"₹\s*\d", r"\binr\s*\d",
        ],
    },
}


def _check_keywords(text: str, patterns: list[str], mode: str) -> tuple[bool, str]:
    """
    Returns (passes: bool, reason: str).
    mode="must_contain"     → at least one pattern must match → passes=True
    mode="must_not_contain" → no pattern must match          → passes=True
    """
    text_lower = text.lower()
    matched = []
    for pat in patterns:
        if re.search(pat, text_lower):
            matched.append(re.sub(r"\\b|\\.", "", pat).strip(".?"))

    if mode == "must_contain":
        if matched:
            return True, f"Found: {', '.join(matched[:3])}"
        return False, "None of the required keywords found"

    if mode == "must_not_contain":
        if not matched:
            return True, "No disqualifying keywords found"
        return False, f"Disqualified by: {', '.join(matched[:3])}"

    return True, ""


def _check_custom_keyword(text: str, keyword: str, mode: str) -> tuple[bool, str]:
    """Single free-text keyword check, case-insensitive."""
    pattern = re.escape(keyword.strip())
    found = bool(re.search(pattern, text, re.IGNORECASE))
    if mode == "must_contain":
        return (True, f"'{keyword}' found") if found else (False, f"'{keyword}' not found")
    else:  # must_not_contain
        return (False, f"Disqualified: '{keyword}' present") if found else (True, f"'{keyword}' absent ✓")


def check_ai_condition(jd_text: str, instruction: str, api_key: str) -> tuple[bool, str]:
    """
    Ask Claude: does this JD satisfy [instruction]? → YES / NO + reason.
    Only called when ai_check mode is selected.
    """
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""You are a job filter assistant. Read the job description below and answer the question.

Question: {instruction}

Reply with EXACTLY one of:
YES - [one sentence reason]
NO - [one sentence reason]

Job Description:
{jd_text[:2000]}"""

    try:
        msg = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=80,
            messages=[{"role": "user", "content": prompt}]
        )
        answer = msg.content[0].text.strip()
        passes = answer.upper().startswith("YES")
        reason = answer.split("-", 1)[-1].strip() if "-" in answer else answer
        return passes, reason
    except Exception as e:
        return True, f"AI check skipped ({e})"


def apply_filters(job: dict, active_conditions: list[dict], api_key: Optional[str] = None) -> tuple[bool, list[dict]]:
    """
    Run all active conditions against the job.
    Returns (all_passed: bool, results: list of {label, passed, reason}).
    """
    jd = job.get("description", "") or ""
    title = job.get("title", "") or ""
    company = job.get("company", "") or ""

    results = []
    all_passed = True

    for cond in active_conditions:
        label = cond.get("label", "Custom rule")
        mode = cond.get("mode", "must_not_contain")
        field = cond.get("field", "jd")

        if field == "title":
            text = title
        elif field == "company":
            text = company
        else:
            # default: jd; if jd empty, fall back to title + company
            text = jd if jd else f"{title} {company}"

        if cond.get("type") == "preset":
            patterns = cond.get("keywords", [])
            passed, reason = _check_keywords(text, patterns, mode)

        elif cond.get("type") == "ai" and api_key:
            passed, reason = check_ai_condition(jd or f"{title} at {company}", cond["instruction"], api_key)

        else:  # free-text keyword
            keyword = cond.get("keyword", "")
            if keyword:
                passed, reason = _check_custom_keyword(text, keyword, mode)
            else:
                passed, reason = True, "Empty condition skipped"

        results.append({"label": label, "passed": passed, "reason": reason})
        if not passed:
            all_passed = False

    return all_passed, results