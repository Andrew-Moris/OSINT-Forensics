import os
import json
import logging
import requests
from datetime import datetime
from core.platforms import restyle_username
from core.archiving import archive_page_silent, wayback_api_lookup, wayback_timeline_traversal, fallback_archive_search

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
            logger.debug(f"Querying Wayback Machine for: {url}")
        clean_url = url.rstrip('/')
        cdx_url = f"http://web.archive.org/cdx/search/cdx?url={clean_url}/*&output=json&fl=timestamp,original,statuscode,digest,length"
        try:
            response = requests.get(cdx_url, headers=self.headers, timeout=5)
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
        except Exception as e:
            logger.debug(f"Wayback lookup error for {url}: {e}")
            return []

    def cross_platform_search(self, username):
        print(f"[{self._get_utc_timestamp()}] [*] Phase 1: Live Web Dorking...", flush=True)
        results = {}
        
        priority_list = ['X', 'Instagram', 'GitHub', 'Facebook', 'LinkedIn', 'YouTube']
        sorted_platforms = sorted(self.platforms.items(), key=lambda x: (x[0] not in priority_list, priority_list.index(x[0]) if x[0] in priority_list else 999))
        
        for platform, config in sorted_platforms:
            style = config.get('format', 'none')
            url_template = config.get('url')
            restyled_name = restyle_username(username, style)
            url = url_template.format(restyled_name)
            try:
                response = requests.get(url, headers=self.headers, timeout=5, allow_redirects=False)
                if response.status_code == 200:
                    print(f"[{self._get_utc_timestamp()}] [+] Found: {platform}", flush=True)
                    found_links = []
                    text = response.text.lower()
                    for p_name, p_config in self.platforms.items():
                        if p_name != platform:
                            domain = p_config.get('url', '').split('/')[2].replace('www.', '')
                            if domain in text:
                                found_links.append(domain)
                    
                    archive_page_silent(url)
                    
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
                
        print(f"[{self._get_utc_timestamp()}] [*] Phase 2: Archives Searching...", flush=True)
        for platform, data in results.items():
            if data["status"] in ["Found", "Potential Hit (Bot Protected)"]:
                print(f"[{self._get_utc_timestamp()}] [*] Searching Archives for: {data['url']}", flush=True)
                try:
                    found_archive = False
                    timeline = wayback_timeline_traversal(data["url"])
                    if timeline:
                        results[platform]["timeline"] = timeline
                        if "Earliest" in timeline:
                            print(f"[{self._get_utc_timestamp()}] [ARCHIVE FOUND] {platform} (Wayback Earliest): {timeline['Earliest'].get('url', '')}", flush=True)
                            found_archive = True
                        if "Latest" in timeline and timeline.get("Earliest", {}).get("timestamp") != timeline["Latest"].get("timestamp"):
                            print(f"[{self._get_utc_timestamp()}] [ARCHIVE FOUND] {platform} (Wayback Latest): {timeline['Latest'].get('url', '')}", flush=True)
                            found_archive = True
                    
                    if not found_archive and data.get("snapshots"):
                        first = data["snapshots"][0]
                        link = f"http://web.archive.org/web/{first.get('timestamp')}/{first.get('original')}"
                        print(f"[{self._get_utc_timestamp()}] [ARCHIVE FOUND] {platform} (Wayback API): {link}", flush=True)
                        found_archive = True

                    if not found_archive:
                        fallback = fallback_archive_search(data["url"])
                        if fallback:
                            print(f"[{self._get_utc_timestamp()}] [ARCHIVE FOUND] {platform} ({fallback['tool']}): {fallback['url']}", flush=True)
                            results[platform]["archive_hits"] = [fallback['url']]

                except Exception as e:
                    logger.debug(f"Phase 2 timeline error for {platform}: {e}")
            elif data["status"] == "Not Found":
                print(f"[{self._get_utc_timestamp()}] [*] Searching Archives for: {data['url']}", flush=True)
                try:
                    found_ghost = False
                    snapshots = wayback_api_lookup(data["url"])
                    if snapshots:
                        results[platform]["status"] = "Ghost Profile Recovered"
                        results[platform]["snapshots"] = snapshots
                        first = snapshots[0]
                        link = f"http://web.archive.org/web/{first.get('timestamp')}/{first.get('original')}" if first.get('timestamp') else ""
                        print(f"[{self._get_utc_timestamp()}] [RECOVERED] {platform} (Wayback API): {link}", flush=True)
                        found_ghost = True

                    if not found_ghost:
                        fallback = fallback_archive_search(data["url"])
                        if fallback:
                            results[platform]["status"] = "Ghost Profile Recovered"
                            print(f"[{self._get_utc_timestamp()}] [RECOVERED] {platform} ({fallback['tool']}): {fallback['url']}", flush=True)
                            results[platform]["archive_hits"] = [fallback['url']]

                except Exception as e:
                    logger.debug(f"Phase 2 ghost recovery error for {platform}: {e}")
                    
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
