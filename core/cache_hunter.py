import os
import json
import logging
import requests
from datetime import datetime

logger = logging.getLogger('OSINT_Forensics')

class CacheHunter:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        }
        from core.platforms import PLATFORM_CONFIG
        self.platforms = PLATFORM_CONFIG

    def _get_utc_timestamp(self):
        return datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] + 'Z'

    def wayback_lookup(self, url, silent=False):
        if not silent:
            logger.info(f"Querying Wayback Machine for: {url}")
        clean_url = url.rstrip('/')
        cdx_url = f"http://web.archive.org/cdx/search/cdx?url={clean_url}/*&output=json&fl=timestamp,original,statuscode,digest,length"
        try:
            response = requests.get(cdx_url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                try:
                    data = response.json()
                    if len(data) > 1:
                        headers = data[0]
                        snapshots = [dict(zip(headers, row)) for row in data[1:]]
                        return snapshots
                except json.JSONDecodeError:
                    pass
            return []
        except Exception:
            return []

    def cross_platform_search(self, username):
        print("[*] Phase 1: Live Discovery...")
        results = {}
        from core.platforms import restyle_username
        for platform, config in self.platforms.items():
            style = config.get('format', 'none')
            url_template = config.get('url')
            restyled_name = restyle_username(username, style)
            url = url_template.format(restyled_name)
            try:
                response = requests.get(url, headers=self.headers, timeout=5, allow_redirects=False)
                if response.status_code == 200:
                    found_links = []
                    text = response.text.lower()
                    for p_name, p_config in self.platforms.items():
                        if p_name != platform:
                            domain = p_config.get('url', '').split('/')[2].replace('www.', '')
                            if domain in text:
                                found_links.append(domain)
                    
                    try:
                        requests.get(f"https://web.archive.org/save/{url}", headers=self.headers, timeout=5)
                    except Exception:
                        try:
                            requests.get(f"https://cachedview.com/en/?url={url}", headers=self.headers, timeout=5)
                        except Exception:
                            pass
                    
                    snapshots = self.wayback_lookup(url, silent=True)
                    results[platform] = {"status": "Found", "url": url, "direct_links": found_links, "snapshots": snapshots}
                elif response.status_code == 404:
                    results[platform] = {"status": "Not Found", "url": url}
                elif response.status_code == 403:
                    results[platform] = {"status": "Potential Hit (Bot Protected)", "url": url}
                else:
                    results[platform] = {"status": f"Status {response.status_code}", "url": url}
            except Exception:
                results[platform] = {"status": "Error", "url": url}
                
        print("[*] Phase 2: Ghost Recovery...")
        for platform, data in results.items():
            if data["status"] == "Not Found":
                snapshots = self.wayback_lookup(data["url"], silent=True)
                if snapshots:
                    results[platform]["status"] = "Ghost Profile (Deleted Evidence Found)"
                    results[platform]["snapshots"] = snapshots
                    print(f"[RECOVERED] {platform}")
                    
        return results

    def detect_cache(self, url):
        logger.info(f"Detecting Google and Bing Cache availability for: {url}")
        cache_results = {}
        
        # Google Cache
        google_url = f"http://webcache.googleusercontent.com/search?q=cache:{url}"
        try:
            g_resp = requests.get(google_url, headers=self.headers, timeout=5)
            cache_results["Google_Cache"] = {
                "available": g_resp.status_code == 200,
                "url": google_url
            }
        except Exception as e:
            cache_results["Google_Cache"] = {"available": False, "error": str(e)}

        # Bing Cache approximation via Bing Search
        bing_url = f"https://www.bing.com/search?q=url:{url}"
        try:
            b_resp = requests.get(bing_url, headers=self.headers, timeout=5)
            cache_results["Bing_Cache"] = {
                "available": b_resp.status_code == 200 and "No results found for" not in b_resp.text,
                "url": bing_url
            }
        except Exception as e:
            cache_results["Bing_Cache"] = {"available": False, "error": str(e)}

        return cache_results

    def generate_report(self, target, is_url=True):
        """
        Executes the relevant hunts based on target type and returns a unified JSON object.
        """
        report = {
            "Target": target,
            "Target_Type": "URL" if is_url else "Username",
            "Forensic Collection Timestamp": self._get_utc_timestamp(),
            "Findings": {}
        }
        
        if is_url:
            report["Findings"]["Wayback_Snapshots"] = self.wayback_lookup(target)
            report["Findings"]["Search_Engine_Cache"] = self.detect_cache(target)
        else:
            report["Findings"]["Cross_Platform_Presence"] = self.cross_platform_search(target)
            
        # Return as unified JSON string
        return json.dumps(report, indent=4)
