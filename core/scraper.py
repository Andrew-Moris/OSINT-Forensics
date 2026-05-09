import os
import time
import hashlib

import logging
import random
from datetime import datetime
import difflib
import requests
import re

# Selenium imports moved inside methods to handle potential environment issues
from bs4 import BeautifulSoup

logger = logging.getLogger('OSINT_Forensics')

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0"
]

class SocialScraper:
    def __init__(self):
        self.evidence_dir = os.environ.get('EVIDENCE_DIR', './evidence')
        if not os.path.exists(self.evidence_dir):
            os.makedirs(self.evidence_dir)

    def _get_utc_timestamp(self):
        return datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] + 'Z'

    def _get_url_md5(self, url):
        return hashlib.md5(url.encode('utf-8')).hexdigest()

    def _get_sha256(self, file_path):
        """Calculate SHA-256 hash of a file for forensic integrity."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def _get_driver(self):
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        # Rotating User-Agent
        user_agent = random.choice(USER_AGENTS)
        chrome_options.add_argument(f"user-agent={user_agent}")
        chrome_options.page_load_strategy = 'eager'
        
        if os.path.exists("/usr/bin/chromium"):
            chrome_options.binary_location = "/usr/bin/chromium"
            
        driver = webdriver.Chrome(options=chrome_options)
        return driver

    def capture_evidence(self, url):
        """Take a full-page snapshot and save to evidence."""
        logger.info(f"Capturing evidence for: {url}")
        driver = self._get_driver()
        try:
            try:
                from selenium.common.exceptions import TimeoutException, WebDriverException
                driver.set_page_load_timeout(15)
                driver.get(url)
                time.sleep(3) # Wait for page load
            except Exception as e:
                logger.warning(f"[SKIPPED] Timeout on {url} (Platform Protected)")
                return None
            
            timestamp = self._get_utc_timestamp()
            safe_time = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            url_hash = self._get_url_md5(url)
            
            # Try to get full page dimensions
            total_height = driver.execute_script("return document.body.parentNode.scrollHeight")
            driver.set_window_size(1920, total_height if total_height > 1080 else 1080)
            
            filename = f"snapshot_{url_hash}_{safe_time}.png"
            filepath = os.path.join(self.evidence_dir, filename)
            
            driver.save_screenshot(filepath)
            screenshot_hash = self._get_sha256(filepath)
            
            # Also save HTML source for text tracking
            html_filename = f"source_{url_hash}_{safe_time}.html"
            html_filepath = os.path.join(self.evidence_dir, html_filename)
            with open(html_filepath, 'w', encoding='utf-8') as f:
                f.write(driver.page_source)
            html_hash = self._get_sha256(html_filepath)
                
            logger.info(f"Evidence saved at {filepath}")
            return {
                "url": url,
                "screenshot_path": filepath,
                "screenshot_hash": screenshot_hash,
                "source_path": html_filepath,
                "source_hash": html_hash,
                "Forensic Collection Timestamp": timestamp,
                "url_md5": url_hash
            }
        finally:
            driver.quit()

    def _extract_exif(self, image_url):
        if not image_url or not image_url.startswith('http'):
            return "No Image URL"
        try:
            resp = requests.get(image_url, timeout=5)
            if resp.status_code == 200:
                if b"Exif" in resp.content[:1024]:
                    return "Exif Data Detected (Potential Geolocation)"
                return "No Exif Metadata"
        except Exception:
            pass
        return "Extraction Failed"

    def extract_profile(self, url):
        """Scrape Bio, Username, Profile Picture URL, Location/Activity."""
        logger.info(f"Extracting profile data for: {url}")
        driver = self._get_driver()
        try:
            try:
                from selenium.common.exceptions import TimeoutException, WebDriverException
                driver.set_page_load_timeout(15)
                driver.get(url)
                time.sleep(3)
            except Exception as e:
                logger.warning(f"[SKIPPED] Timeout on {url} (Platform Protected)")
                return {
                    "target_url": url,
                    "extracted": {
                        "Username": "Data Retrieval Timed Out",
                        "Bio": "Data Retrieval Timed Out (Platform Protected)",
                        "Profile_Picture_URL": None,
                        "Location_Activity_Patterns": ["Data Retrieval Timed Out (Platform Protected)"],
                        "Website_Links": ["Data Retrieval Timed Out (Platform Protected)"],
                        "Exif_Data": "Data Retrieval Timed Out (Platform Protected)"
                    },
                    "Forensic Collection Timestamp": self._get_utc_timestamp()
                }
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Heuristic extraction
            title = soup.title.string if soup.title else ""
            
            username = None
            h1 = soup.find('h1')
            if h1:
                username = h1.get_text(strip=True)
            
            bio = None
            meta_desc = soup.find('meta', attrs={'name': 'description'}) or \
                        soup.find('meta', attrs={'property': 'og:description'}) or \
                        soup.find('meta', attrs={'name': 'bio'}) or \
                        soup.find('meta', attrs={'property': 'bio'})
            if meta_desc:
                bio = meta_desc.get('content')
            else:
                for meta in soup.find_all('meta'):
                    attrs_str = str(meta.attrs).lower()
                    if 'og:description' in attrs_str or 'description' in attrs_str or 'bio' in attrs_str:
                        content = meta.get('content')
                        if content:
                            bio = content
                            break
                            
            if not bio:
                raw_text = soup.get_text(separator=' ').replace('\n', ' ')
                sentences = raw_text.split('.')
                bio_matches = []
                for s in sentences:
                    s_lower = s.lower()
                    if any(kw in s_lower for kw in ['bio', 'developer', 'enthusiast', 'founder', 'student', 'engineer', 'based in', 'living in']):
                        bio_matches.append(s.strip() + '.')
                if bio_matches:
                    bio = " ".join(set(bio_matches[:2])).strip()
                
            profile_pic = None
            meta_img = soup.find('meta', attrs={'property': 'og:image'}) or \
                       soup.find('meta', attrs={'name': 'og:image'}) or \
                       soup.find('link', attrs={'rel': 'icon'})
            if meta_img:
                profile_pic = meta_img.get('content') or meta_img.get('href')
                
            location_activity = []
            # Look for typical activity/location hints in small text blocks
            for el in soup.find_all(['span', 'div', 'p']):
                text = el.get_text(strip=True)
                if len(text) < 100:
                    text_lower = text.lower()
                    if any(kw in text_lower for kw in ['lives in', 'location:', 'based in', 'from', 'located in']):
                        location_activity.append(text)
                        
            if not location_activity:
                loc_matches = re.findall(r'(?:location|based in|from|lives in)[\s:]+([A-Za-z\s,]{3,30})', soup.get_text(separator=' '), re.IGNORECASE)
                if loc_matches:
                    location_activity.extend(loc_matches[:2])
                        
            location_activity = list(set(location_activity))
            
            website_links = []
            if bio:
                website_links.extend(re.findall(r'(https?://[^\s]+)', bio))
                
            for a in soup.find_all('a', href=True):
                href = a['href']
                if href.startswith('http') and url not in href:
                    if not any(nav in href.lower() for nav in ['features', 'solutions', 'docs']):
                        website_links.append(href)
            website_links = list(set(website_links))[:10]
            
            exif_data = self._extract_exif(profile_pic)
            
            profile_data = {
                "target_url": url,
                "extracted": {
                    "Username": username or title,
                    "Bio": bio,
                    "Profile_Picture_URL": profile_pic,
                    "Location_Activity_Patterns": location_activity,
                    "Website_Links": website_links,
                    "Exif_Data": exif_data
                },
                "Forensic Collection Timestamp": self._get_utc_timestamp()
            }
            
            logger.info("Profile extraction complete.")
            return profile_data
        finally:
            driver.quit()

    def track_changes(self, url):
        """Compare current content with previous snapshot."""
        logger.info(f"Tracking changes for: {url}")
        driver = self._get_driver()
        try:
            try:
                driver.set_page_load_timeout(15)
                driver.get(url)
                time.sleep(3)
            except (TimeoutException, WebDriverException) as e:
                logger.warning(f"[SKIPPED] Timeout on {url} (Platform Protected)")
                return {"status": "Tracking Failed (Platform Protected/Timeout)", "Forensic Collection Timestamp": self._get_utc_timestamp()}
            
            current_soup = BeautifulSoup(driver.page_source, 'html.parser')
            current_text = current_soup.get_text(separator='\n', strip=True)
            
            url_hash = self._get_url_md5(url)
            
            # Find the latest previous source snapshot
            html_files = []
            for f in os.listdir(self.evidence_dir):
                if f.startswith(f"source_{url_hash}_") and f.endswith(".html"):
                    html_files.append(os.path.join(self.evidence_dir, f))
                    
            if not html_files:
                logger.info("No previous snapshot found. Taking initial snapshot.")
                # Automatically capture first evidence since there are no previous snapshots
                self.capture_evidence(url)
                return {
                    "status": "No previous snapshot to compare. Initial snapshot taken.",
                    "Forensic Collection Timestamp": self._get_utc_timestamp()
                }
                
            html_files.sort(reverse=True)
            latest_prev_path = html_files[0]
            
            with open(latest_prev_path, 'r', encoding='utf-8') as f:
                prev_source = f.read()
                
            prev_soup = BeautifulSoup(prev_source, 'html.parser')
            prev_text = prev_soup.get_text(separator='\n', strip=True)
            
            diff = list(difflib.unified_diff(
                prev_text.splitlines(),
                current_text.splitlines(),
                fromfile='Previous Snapshot',
                tofile='Current Snapshot',
                lineterm=''
            ))
            
            timestamp = self._get_utc_timestamp()
            safe_time = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            
            if diff:
                diff_filename = f"diff_{url_hash}_{safe_time}.txt"
                diff_filepath = os.path.join(self.evidence_dir, diff_filename)
                with open(diff_filepath, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(diff))
                logger.warning(f"Changes detected! Diff saved to {diff_filename}")
                return {
                    "status": "Changes Detected",
                    "diff_file": diff_filepath,
                    "changes_count": len(diff),
                    "Forensic Collection Timestamp": timestamp
                }
            else:
                logger.info("No changes detected since last snapshot.")
                return {
                    "status": "No Changes",
                    "Forensic Collection Timestamp": timestamp
                }
                
        finally:
            driver.quit()
