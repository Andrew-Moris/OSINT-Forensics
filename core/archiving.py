# core/archiving.py
import requests
import logging

logger = logging.getLogger('OSINT_Forensics')

ARCHIVE_SERVICES = {
    "Wayback_List": "https://web.archive.org/web/*/{}"
}

def generate_archive_links(target_url):
    """Generates all forensic links for a specific profile URL."""
    return {service: pattern.format(target_url) for service, pattern in ARCHIVE_SERVICES.items()}

def archive_page_silent(url):
    """Silently attempt to save to Wayback Machine."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        requests.get(f"https://web.archive.org/save/{url}", headers=headers, timeout=5)
    except Exception:
        pass