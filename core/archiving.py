# core/archiving.py
import requests
import logging
import hashlib
import time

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

def verify_and_hash_archive(archive_url):
    """Verifies content is not an empty skeleton, uses Selenium fallback, and returns (is_valid, sha256)."""
    try:
        resp = requests.get(archive_url, timeout=15)
        text = resp.text
        is_empty = len(text) < 2000 or "Got an HTTP 301 response" in text or "Page cannot be displayed" in text
        
        if is_empty:
            logger.info(f"Empty skeleton detected for {archive_url}. Triggering Selenium fallback...")
            try:
                from core.scraper import SocialScraper
                import sys
                
                # Check if driver is already initialized in main, else set it up
                driver = None
                if 'main' in sys.modules and hasattr(sys.modules['main'], 'setup_selenium'):
                    driver = sys.modules['main'].setup_selenium()
                else:
                    from selenium import webdriver
                    from selenium.webdriver.chrome.options import Options
                    chrome_options = Options()
                    chrome_options.add_argument("--headless")
                    chrome_options.add_argument("--no-sandbox")
                    chrome_options.add_argument("--disable-dev-shm-usage")
                    chrome_options.binary_location = "/usr/bin/chromium"
                    driver = webdriver.Chrome(options=chrome_options)
                    
                scraper = SocialScraper()
                scraper.driver = driver
                driver.get(archive_url)
                time.sleep(3)
                text = driver.page_source
                if len(text) < 2000:
                    return False, None
            except Exception as e:
                logger.debug(f"Selenium fallback failed: {e}")
                return False, None

        # valid HTML recovered, calculate SHA-256
        sha256_hash = hashlib.sha256(text.encode('utf-8', errors='ignore')).hexdigest()
        logger.info(f"Recovered valid HTML. SHA-256: {sha256_hash}")
        
        try:
            from core.database import ForensicDatabase
            db = ForensicDatabase()
            db.log_event("RECOVER_HTML_SOURCE", archive_url, sha256_hash)
        except Exception:
            pass
            
        return True, sha256_hash
    except Exception as e:
        logger.debug(f"Verification error: {e}")
        return False, None

def wayback_api_lookup(url):
    """Silent lookup using Wayback API with Content-Aware Validation and Skeleton HTML fix."""
    api_url = ARCHIVE_SERVICES["Wayback_API"].format(url)
    try:
        response = requests.get(api_url, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("archived_snapshots", {}).get("closest"):
                closest = data["archived_snapshots"]["closest"]
                ts = closest.get("timestamp")
                if ts:
                    archive_url = f"http://web.archive.org/web/{ts}id_/{url}"
                    is_valid, sha = verify_and_hash_archive(archive_url)
                    if is_valid:
                        closest["url"] = archive_url
                        return [{"timestamp": ts, "original": archive_url, "sha256": sha}]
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
                    archive_url = f"http://web.archive.org/web/{ts}id_/{url}"
                    is_valid, sha = verify_and_hash_archive(archive_url)
                    if is_valid:
                        closest["url"] = archive_url
                        timeline["Latest"] = closest
        
        # Earliest (using timestamp 19900101)
        response_early = requests.get(f"{api_url}&timestamp=19900101", timeout=15)
        if response_early.status_code == 200:
            data = response_early.json()
            if data.get("archived_snapshots", {}).get("closest"):
                closest = data["archived_snapshots"]["closest"]
                ts = closest.get("timestamp")
                if ts:
                    archive_url = f"http://web.archive.org/web/{ts}id_/{url}"
                    is_valid, sha = verify_and_hash_archive(archive_url)
                    if is_valid:
                        closest["url"] = archive_url
                        timeline["Earliest"] = closest
    except Exception as e:
        logger.debug(f"Wayback Timeline API error for {url}: {e}")
    
    return timeline if timeline else None

def fallback_archive_search(url):
    """Deeply search archival tools sequentially with negative signature validation."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}
    negative_signatures = ['did not match any documents', 'no results', '404 not found', 'capture does not exist', 'no cache found']

    def validate_and_hash(archive_url):
        try:
            resp = requests.get(archive_url, headers=headers, timeout=15)
            if resp.status_code in [200, 429]:
                text = resp.text
                text_lower = text.lower()
                if not any(sig in text_lower for sig in negative_signatures):
                    sha256_hash = hashlib.sha256(text.encode('utf-8', errors='ignore')).hexdigest()
                    try:
                        from core.database import ForensicDatabase
                        db = ForensicDatabase()
                        db.log_event("RECOVER_HTML_SOURCE", archive_url, sha256_hash)
                    except Exception:
                        pass
                    return True
        except Exception:
            pass
        return False

    # 2. Archive.ph
    archive_ph_url = ARCHIVE_SERVICES["ArchivePh_View"].format(url)
    if validate_and_hash(archive_ph_url):
        return {"tool": "Archive.ph", "url": archive_ph_url}

    # 3. Google Cache
    google_cache_url = ARCHIVE_SERVICES["Google_Cache"].format(url)
    if validate_and_hash(google_cache_url):
        return {"tool": "Google Cache", "url": google_cache_url}

    # 4. CachedView
    cachedview_url = ARCHIVE_SERVICES["CachedView"].format(url)
    if validate_and_hash(cachedview_url):
        return {"tool": "CachedView", "url": cachedview_url}

    return None

def archive_page_silent(url):
    """Silently attempt to save to multiple archives."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}
    
    # Wayback Machine Save
    try:
        requests.get(f"https://web.archive.org/save/{url}", headers=headers, timeout=5)
    except Exception:
        pass

    # Archive.ph Save
    try:
        requests.get(f"https://archive.ph/submit/?url={url}", headers=headers, timeout=5)
    except Exception:
        pass