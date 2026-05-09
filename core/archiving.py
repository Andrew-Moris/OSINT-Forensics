# core/archiving.py
import requests
import logging

logger = logging.getLogger('OSINT_Forensics')

ARCHIVE_SERVICES = {
    "Wayback_List": "https://web.archive.org/web/*/{}",
    "Wayback_Latest": "https://web.archive.org/web/{}",
    "Wayback_API": "https://archive.org/wayback/available?url={}",
    "ArchivePh_View": "https://archive.ph/{}",
    "CachedView": "https://cachedview.com/en/?url={}",
    "Google_Cache": "https://www.google.com/search?q=cache:{}",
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
                return [{"timestamp": closest.get("timestamp"), "original": closest.get("url")}]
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
                timeline["Latest"] = data["archived_snapshots"]["closest"]
        
        # Earliest (using timestamp 19900101)
        response_early = requests.get(f"{api_url}&timestamp=19900101", timeout=15)
        if response_early.status_code == 200:
            data = response_early.json()
            if data.get("archived_snapshots", {}).get("closest"):
                timeline["Earliest"] = data["archived_snapshots"]["closest"]
    except requests.exceptions.Timeout:
        logger.debug(f"Wayback Timeline API timeout for {url}")
    except Exception as e:
        logger.debug(f"Wayback Timeline API error for {url}: {e}")
    
    return timeline if timeline else None

def fallback_archive_search(url):
    """Deeply search 5 archival tools sequentially. Returns the first successful hit."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}
    
    # 2. Archive.ph
    archive_ph_url = ARCHIVE_SERVICES["ArchivePh_View"].format(url)
    try:
        resp = requests.get(archive_ph_url, headers=headers, timeout=15)
        # Archive.ph often returns 200, but if "No results" is present, it's a miss
        if resp.status_code in [200, 429] and "No results" not in resp.text:
            return {"tool": "Archive.ph", "url": archive_ph_url}
    except Exception as e:
        logger.debug(f"Archive.ph error for {url}: {e}")

    # 3. Google Cache
    google_cache_url = ARCHIVE_SERVICES["Google_Cache"].format(url)
    try:
        resp = requests.get(google_cache_url, headers=headers, timeout=10)
        if resp.status_code == 200 and "did not match any documents" not in resp.text.lower():
            return {"tool": "Google Cache", "url": google_cache_url}
    except Exception as e:
        logger.debug(f"Google Cache error for {url}: {e}")

    # 4. CachedView (always returns 200, but we provide it as a fallback)
    cachedview_url = ARCHIVE_SERVICES["CachedView"].format(url)
    try:
        resp = requests.get(cachedview_url, headers=headers, timeout=10)
        if resp.status_code == 200:
            return {"tool": "CachedView", "url": cachedview_url}
    except Exception as e:
        logger.debug(f"CachedView error for {url}: {e}")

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