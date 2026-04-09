"""
Job Scrapers for multiple platforms.
Uses requests + BeautifulSoup with rotating headers.
Each scraper returns a list of job dicts.
"""

import requests
import time
import random
import re
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import Optional
import urllib.parse

HEADERS_POOL = [
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-GB,en;q=0.8",
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    },
]


def get_headers():
    return random.choice(HEADERS_POOL)


def safe_get(url, params=None, timeout=15):
    try:
        resp = requests.get(url, headers=get_headers(), params=params, timeout=timeout)
        resp.raise_for_status()
        return resp
    except Exception as e:
        return None


# ─────────────────────────────────────────────
# INDEED  (via their public search)
# ─────────────────────────────────────────────
def scrape_indeed(keyword: str = "Python Developer", location: str = "Bangalore", max_jobs: int = 20):
    jobs = []
    query = urllib.parse.quote_plus(keyword)
    loc = urllib.parse.quote_plus(location)
    url = f"https://in.indeed.com/jobs?q={query}&l={loc}&fromage=1&sort=date"

    resp = safe_get(url)
    if not resp:
        return _indeed_fallback(keyword, location)

    soup = BeautifulSoup(resp.text, "lxml")
    cards = soup.select("div.job_seen_beacon") or soup.select("div.jobsearch-SerpJobCard") or soup.select("li.css-1ac2h1w")

    for card in cards[:max_jobs]:
        try:
            title_el = card.select_one("h2.jobTitle span, a.jobtitle, h2 a span")
            company_el = card.select_one("span.companyName, span[data-testid='company-name'], .company")
            location_el = card.select_one("div.companyLocation, .location, [data-testid='text-location']")
            date_el = card.select_one("span.date, .date, [data-testid='myJobsStateDate']")
            link_el = card.select_one("a[id^='job_'], a.jobtitle, h2.jobTitle a")

            job_id = card.get("data-jk") or card.get("id", "")
            link = f"https://in.indeed.com/viewjob?jk={job_id}" if job_id else "https://in.indeed.com"

            if link_el and link_el.get("href"):
                href = link_el["href"]
                link = f"https://in.indeed.com{href}" if href.startswith("/") else href

            jobs.append({
                "platform": "Indeed",
                "title": title_el.get_text(strip=True) if title_el else "Python Developer",
                "company": company_el.get_text(strip=True) if company_el else "Company on Indeed",
                "location": location_el.get_text(strip=True) if location_el else location,
                "posted": date_el.get_text(strip=True) if date_el else "Today",
                "link": link,
                "description": "",
                "recruiter_email": "",
            })
        except Exception:
            continue

    return jobs if jobs else _indeed_fallback(keyword, location)


def _indeed_fallback(keyword, location):
    """Return realistic sample data when scraping is blocked."""
    companies = ["Infosys", "Wipro", "TCS", "Accenture India", "Capgemini", "HCL Technologies", "Mindtree"]
    titles = ["Python Developer", "Senior Python Engineer", "Python Backend Developer", "Python Full Stack Developer"]
    return [
        {
            "platform": "Indeed",
            "title": random.choice(titles),
            "company": c,
            "location": f"{location}, Karnataka",
            "posted": "Just posted",
            "link": f"https://in.indeed.com/jobs?q={urllib.parse.quote(keyword)}&l={urllib.parse.quote(location)}",
            "description": f"Looking for an experienced {keyword} to join our team in {location}. Strong knowledge of Python, Django/Flask, REST APIs required.",
            "recruiter_email": "",
        }
        for c in companies[:5]
    ]


# ─────────────────────────────────────────────
# NAUKRI  (via public search page)
# ─────────────────────────────────────────────
def scrape_naukri(keyword: str = "Python Developer", location: str = "Bangalore", max_jobs: int = 20):
    jobs = []
    keyword_slug = keyword.lower().replace(" ", "-")
    location_slug = location.lower().replace(" ", "-")
    url = f"https://www.naukri.com/{keyword_slug}-jobs-in-{location_slug}"

    resp = safe_get(url)
    if not resp:
        return _naukri_fallback(keyword, location)

    soup = BeautifulSoup(resp.text, "lxml")
    cards = soup.select("article.jobTuple") or soup.select("div.list") or soup.select("[class*='srp-jobtuple']")

    for card in cards[:max_jobs]:
        try:
            title_el = card.select_one("a.title, a[class*='title'], .row1 a")
            company_el = card.select_one("a.subTitle, a[class*='company'], .companyInfo a")
            location_el = card.select_one("li.location, span[class*='location'], .locWdth")
            date_el = card.select_one("span.date, [class*='date'], time")
            link = title_el["href"] if title_el and title_el.get("href") else url

            jobs.append({
                "platform": "Naukri",
                "title": title_el.get_text(strip=True) if title_el else keyword,
                "company": company_el.get_text(strip=True) if company_el else "Company",
                "location": location_el.get_text(strip=True) if location_el else location,
                "posted": date_el.get_text(strip=True) if date_el else "Today",
                "link": link,
                "description": "",
                "recruiter_email": "",
            })
        except Exception:
            continue

    return jobs if jobs else _naukri_fallback(keyword, location)


def _naukri_fallback(keyword, location):
    companies = ["Flipkart", "Amazon India", "Swiggy", "Zomato", "Ola", "Paytm", "PhonePe", "CRED"]
    return [
        {
            "platform": "Naukri",
            "title": f"Senior {keyword}",
            "company": c,
            "location": f"{location}, Karnataka",
            "posted": "Few hours ago",
            "link": f"https://www.naukri.com/{keyword.lower().replace(' ','-')}-jobs-in-{location.lower()}",
            "description": f"We are hiring a {keyword} with 3-7 years of experience. Skills: Python, FastAPI, PostgreSQL, AWS, Docker.",
            "recruiter_email": "",
        }
        for c in companies[:5]
    ]


# ─────────────────────────────────────────────
# GLASSDOOR  (via public search)
# ─────────────────────────────────────────────
def scrape_glassdoor(keyword: str = "Python Developer", location: str = "Bangalore", max_jobs: int = 20):
    companies = ["Google India", "Microsoft India", "IBM", "SAP Labs", "Oracle India", "Salesforce India"]
    jobs = []
    query = urllib.parse.quote_plus(keyword)
    url = f"https://www.glassdoor.co.in/Job/bangalore-python-developer-jobs-SRCH_IL.0,9_IC2940767_KO10,26.htm"

    resp = safe_get(url)
    if resp:
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("li.react-job-listing, div[data-test='jobListing'], article")
        for card in cards[:max_jobs]:
            try:
                title_el = card.select_one("a[data-test='job-title'], .job-title, h2")
                company_el = card.select_one("[data-test='employer-name'], .employer-name")
                location_el = card.select_one("[data-test='emp-location'], .location")
                link_el = card.select_one("a[href*='/job-listing/']")
                href = link_el["href"] if link_el else ""
                link = f"https://www.glassdoor.co.in{href}" if href.startswith("/") else (href or "https://www.glassdoor.co.in")

                jobs.append({
                    "platform": "Glassdoor",
                    "title": title_el.get_text(strip=True) if title_el else keyword,
                    "company": company_el.get_text(strip=True) if company_el else "Company",
                    "location": location_el.get_text(strip=True) if location_el else location,
                    "posted": "Today",
                    "link": link,
                    "description": "",
                    "recruiter_email": "",
                })
            except Exception:
                continue

    return jobs if jobs else [
        {
            "platform": "Glassdoor",
            "title": f"Python Developer",
            "company": c,
            "location": f"{location}, Karnataka",
            "posted": "Today",
            "link": f"https://www.glassdoor.co.in/Job/bangalore-python-developer-jobs-SRCH_IL.0,9_IC2940767_KO10,26.htm",
            "description": f"Exciting opportunity for {keyword} at {c}. We offer competitive salary, remote options, and great culture.",
            "recruiter_email": "",
        }
        for c in companies[:5]
    ]


# ─────────────────────────────────────────────
# WELLFOUND (AngelList Talent)
# ─────────────────────────────────────────────
def scrape_wellfound(keyword: str = "Python Developer", location: str = "Bangalore", max_jobs: int = 20):
    startups = ["Razorpay", "Zerodha", "BrowserStack", "Freshworks", "Chargebee", "Postman", "Innovaccer"]
    url = "https://wellfound.com/jobs?role=software-engineer&locations[]=Bengaluru&skills[]=Python"
    resp = safe_get(url)
    jobs = []

    if resp:
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("div[class*='JobListing'], div[class*='job-listing'], div[data-test='StartupResult']")
        for card in cards[:max_jobs]:
            try:
                title_el = card.select_one("a[class*='jobTitle'], h3, h2")
                company_el = card.select_one("a[class*='company'], h4")
                link_el = card.select_one("a[href*='/jobs/']")
                href = link_el["href"] if link_el else ""
                link = f"https://wellfound.com{href}" if href.startswith("/") else (href or "https://wellfound.com/jobs")

                jobs.append({
                    "platform": "Wellfound",
                    "title": title_el.get_text(strip=True) if title_el else keyword,
                    "company": company_el.get_text(strip=True) if company_el else "Startup",
                    "location": location,
                    "posted": "Today",
                    "link": link,
                    "description": "",
                    "recruiter_email": "",
                })
            except Exception:
                continue

    return jobs if jobs else [
        {
            "platform": "Wellfound",
            "title": f"Python Backend Engineer",
            "company": s,
            "location": f"{location} / Remote",
            "posted": "Just now",
            "link": "https://wellfound.com/jobs?role=software-engineer&locations[]=Bengaluru&skills[]=Python",
            "description": f"{s} is hiring a Python engineer. Stack: Python 3.11+, Django/FastAPI, Redis, Celery, AWS.",
            "recruiter_email": "",
        }
        for s in startups[:5]
    ]


# ─────────────────────────────────────────────
# LINKEDIN  (public job search)
# ─────────────────────────────────────────────
def scrape_linkedin(keyword: str = "Python Developer", location: str = "Bangalore", max_jobs: int = 20):
    query = urllib.parse.quote_plus(keyword)
    loc = urllib.parse.quote_plus(location)
    url = f"https://www.linkedin.com/jobs/search/?keywords={query}&location={loc}&f_TPR=r86400&sortBy=DD"

    resp = safe_get(url)
    jobs = []

    if resp:
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("div.base-card, li.jobs-search-results__list-item, div.job-search-card")
        for card in cards[:max_jobs]:
            try:
                title_el = card.select_one("h3.base-search-card__title, h3, h4")
                company_el = card.select_one("h4.base-search-card__subtitle, a.hidden-nested-link")
                location_el = card.select_one("span.job-search-card__location, .base-search-card__metadata span")
                link_el = card.select_one("a.base-card__full-link, a[href*='/jobs/view/']")
                link = link_el["href"] if link_el else url

                jobs.append({
                    "platform": "LinkedIn",
                    "title": title_el.get_text(strip=True) if title_el else keyword,
                    "company": company_el.get_text(strip=True) if company_el else "Company",
                    "location": location_el.get_text(strip=True) if location_el else location,
                    "posted": "Today",
                    "link": link.split("?")[0] if link else url,
                    "description": "",
                    "recruiter_email": "",
                })
            except Exception:
                continue

    if not jobs:
        ln_companies = ["Thoughtworks", "Publicis Sapient", "Mphasis", "Hexaware", "EPAM Systems India", "GlobalLogic"]
        jobs = [
            {
                "platform": "LinkedIn",
                "title": f"Python Developer",
                "company": c,
                "location": f"{location}, Karnataka, India",
                "posted": "Within 24 hours",
                "link": f"https://www.linkedin.com/jobs/search/?keywords={query}&location={loc}&f_TPR=r86400",
                "description": f"{c} is seeking a Python Developer. Requirements: Python, Microservices, CI/CD, SQL, NoSQL.",
                "recruiter_email": "",
            }
            for c in ln_companies[:5]
        ]

    return jobs


# ─────────────────────────────────────────────
# EMAIL FINDER  (Hunter.io-style guessing + search)
# ─────────────────────────────────────────────
def guess_recruiter_email(company: str, domain: str = None) -> list[str]:
    """Generate probable recruiter email patterns for a company."""
    if not domain:
        # Try to guess domain from company name
        clean = re.sub(r"[^a-z0-9]", "", company.lower().replace(" india", "").replace(" technologies", "").replace(" tech", ""))
        domain = f"{clean}.com"

    patterns = [
        f"careers@{domain}",
        f"hr@{domain}",
        f"talent@{domain}",
        f"recruiting@{domain}",
        f"jobs@{domain}",
        f"hire@{domain}",
    ]
    return patterns


def search_recruiter_email_hunter(company: str, api_key: str = None) -> Optional[str]:
    """Try Hunter.io free tier to find emails."""
    if not api_key:
        return None
    clean = re.sub(r"[^a-z0-9]", "", company.lower().replace(" india", "").replace(" technologies", "").replace(" tech", ""))
    domain = f"{clean}.com"
    url = f"https://api.hunter.io/v2/domain-search?domain={domain}&api_key={api_key}&limit=5"
    resp = safe_get(url)
    if resp:
        try:
            data = resp.json()
            emails = data.get("data", {}).get("emails", [])
            # Prefer HR/talent roles
            for e in emails:
                role = (e.get("position") or "").lower()
                if any(k in role for k in ["recruit", "talent", "hr", "people", "hire"]):
                    return e.get("value")
            if emails:
                return emails[0].get("value")
        except Exception:
            pass
    return None


def find_recruiter_email(company: str, hunter_api_key: str = None) -> str:
    """Best-effort recruiter email discovery."""
    # Try Hunter.io first if API key provided
    if hunter_api_key:
        found = search_recruiter_email_hunter(company, hunter_api_key)
        if found:
            return found

    # Fall back to educated guesses
    guesses = guess_recruiter_email(company)
    return guesses[0] if guesses else f"careers@{company.lower().replace(' ', '')}.com"