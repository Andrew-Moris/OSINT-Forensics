# core/archiving.py
import requests
import logging

logger = logging.getLogger('OSINT_Forensics')

ARCHIVE_SERVICES = {
    "Wayback_List": "https://web.archive.org/web/*/{}",
    "Wayback_Latest": "https://web.archive.org/web/{}",
    "Wayback_API": "https://archive.org/wayback/available?url={}",
}

def generate_archive_links(target_url):
    """Generates all forensic links for a specific profile URL."""
    return {service: pattern.format(target_url) for service, pattern in ARCHIVE_SERVICES.items()}

def wayback_api_lookup(url):
    """Silent lookup using Wayback API."""
    api_url = ARCHIVE_SERVICES["Wayback_API"].format(url)
    try:
        response = requests.get(api_url, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("archived_snapshots", {}).get("closest"):
                closest = data["archived_snapshots"]["closest"]
                ts = closest.get("timestamp")
                if ts:
                    closest["url"] = f"http://web.archive.org/web/{ts}id_/{url}"
                return [{"timestamp": ts, "original": url, "url": closest.get("url")}]
    except requests.exceptions.Timeout:
        logger.debug(f"Wayback API timeout for {url}")
    except Exception as e:
        logger.debug(f"Wayback API error for {url}: {e}")
    return []

def wayback_timeline_traversal(url):
    """BFS Timeline Traversal: Get Earliest and Latest snapshots using Wayback API."""
    api_url = ARCHIVE_SERVICES["Wayback_API"].format(url)
    timeline = {}
    try:
        # Latest
        response = requests.get(api_url, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("archived_snapshots", {}).get("closest"):
                closest = data["archived_snapshots"]["closest"]
                ts = closest.get("timestamp")
                if ts:
                    closest["url"] = f"http://web.archive.org/web/{ts}id_/{url}"
                timeline["Latest"] = closest
        
        # Earliest (using timestamp 19900101)
        response_early = requests.get(f"{api_url}&timestamp=19900101", timeout=15)
        if response_early.status_code == 200:
            data = response_early.json()
            if data.get("archived_snapshots", {}).get("closest"):
                closest = data["archived_snapshots"]["closest"]
                ts = closest.get("timestamp")
                if ts:
                    closest["url"] = f"http://web.archive.org/web/{ts}id_/{url}"
                timeline["Earliest"] = closest
    except requests.exceptions.Timeout:
        logger.debug(f"Wayback Timeline API timeout for {url}")
    except Exception as e:
        logger.debug(f"Wayback Timeline API error for {url}: {e}")
    
    return timeline if timeline else None

def fallback_archive_search(url):
    """Fallback archive search is currently disabled as the underlying tools were removed."""
    return None

def archive_page_silent(url):
    """Silently attempt to save to multiple archives."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}
    
    # Wayback Machine Save
    try:
        requests.get(f"https://web.archive.org/save/{url}", headers=headers, timeout=5)
    except requests.exceptions.Timeout:
        logger.debug(f"Wayback save timeout for {url}")
    except Exception:
        pass

    # Archive.ph Save
    try:
        requests.get(f"https://archive.ph/submit/?url={url}", headers=headers, timeout=5)
    except requests.exceptions.Timeout:
        logger.debug(f"Archive.ph save timeout for {url}")
    except Exception:
        pass