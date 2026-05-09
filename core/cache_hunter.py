import os
import json
import logging
import requests
from datetime import datetime
from core.platforms import restyle_username
from core.archiving import archive_page_silent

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
        import concurrent.futures
        print(f"[{self._get_utc_timestamp()}] [*] Phase 1: Live Web Dorking...", flush=True)
        results = {}
        
        priority_list = ['X', 'Instagram', 'GitHub', 'Facebook', 'LinkedIn', 'YouTube']
        sorted_platforms = sorted(self.platforms.items(), key=lambda x: (x[0] not in priority_list, priority_list.index(x[0]) if x[0] in priority_list else 999))

        def check_platform(platform, config):
            style = config.get('format', 'none')
            url_template = config.get('url')
            restyled_name = restyle_username(username, style)
            url = url_template.format(restyled_name)
            try:
                response = requests.get(url, headers=self.headers, timeout=10, allow_redirects=False)
                if response.status_code == 200:
                    found_links = []
                    text = response.text.lower()
                    for p_name, p_config in self.platforms.items():
                        if p_name != platform:
                            try:
                                domain = p_config.get('url', '').split('/')[2].replace('www.', '')
                                if domain in text:
                                    found_links.append(domain)
                            except IndexError:
                                pass
                    
                    archive_page_silent(url)
                    snapshots = self.wayback_lookup(url, silent=True)
                    return platform, {"status": "Found", "url": url, "direct_links": found_links, "snapshots": snapshots}
                elif response.status_code == 404:
                    return platform, {"status": "Not Found", "url": url}
                elif response.status_code == 403:
                    return platform, {"status": "Potential Hit (Bot Protected)", "url": url}
                else:
                    return platform, {"status": f"Status {response.status_code}", "url": url}
            except Exception:
                return platform, {"status": "Error", "url": url}

        # Run concurrent checks
        import time
        import sys
        
        print("\n\033[35m╭─────────────────────────────────────────────────────────────╮\033[0m")
        print("\033[35m│\033[0m  \033[1mOSINT FORENSICS » DEEP SEARCH ENGINE ACTIVATED\033[0m             \033[35m│\033[0m")
        print("\033[35m╰─────────────────────────────────────────────────────────────╯\033[0m\n")
        
        total = len(sorted_platforms)
        completed = 0
        start_time = time.time()
        spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            future_to_platform = {executor.submit(check_platform, p, c): p for p, c in sorted_platforms}
            for future in concurrent.futures.as_completed(future_to_platform):
                platform = future_to_platform[future]
                completed += 1
                try:
                    p_name, data = future.result()
                    results[p_name] = data
                    if data["status"] in ["Found", "Potential Hit (Bot Protected)"]:
                        sys.stdout.write('\r\033[K')
                        print(f"\033[32m⟡ IDENTIFIED:\033[0m {p_name:<11} \033[90m→\033[0m \033[36m{data['url']}\033[0m", flush=True)
                except Exception as e:
                    results[platform] = {"status": "Error", "url": ""}
                
                elapsed = time.time() - start_time
                if completed > 0:
                    eta = int((elapsed / completed) * (total - completed))
                else:
                    eta = 0
                    
                pct = (completed / total) * 100
                filled = int(40 * completed // total)
                bar = '▓' * filled + '░' * (40 - filled)
                spin = spinner[completed % len(spinner)]
                
                sys.stdout.write(f"\r\033[K\033[36m{spin} ANALYZING:\033[0m \033[90m{bar}\033[0m {pct:.1f}% | ETA: {eta}s | TARGET: {platform:<15}")
                sys.stdout.flush()
                
        sys.stdout.write('\r\033[K\n')
        sys.stdout.flush()

        print("\n\033[35m╭─────────────────────────────────────────────────────────────╮\033[0m")
        print("\033[35m│\033[0m  \033[1mOSINT FORENSICS » ARCHIVAL GHOST RECOVERY ENGINE\033[0m           \033[35m│\033[0m")
        print("\033[35m╰─────────────────────────────────────────────────────────────╯\033[0m\n")
        
        total_p2 = len(results)
        completed_p2 = 0
        start_time_p2 = time.time()

        for platform, data in results.items():
            completed_p2 += 1
            url = data['url']
            merged_link = f"https://web.archive.org/web/*/{url}"
            
            if data["status"] in ["Found", "Potential Hit (Bot Protected)"]:
                sys.stdout.write('\r\033[K')
                print(f"\033[32m⟡ ARCHIVE FOUND:\033[0m {platform:<15} \033[90m→\033[0m \033[36m{merged_link}\033[0m", flush=True)
                results[platform]["archive_hits"] = [merged_link]
            elif data["status"] == "Not Found":
                results[platform]["status"] = "Ghost Profile Recovered"
                sys.stdout.write('\r\033[K')
                print(f"\033[33m⟡ RECOVERED:\033[0m     {platform:<15} \033[90m→\033[0m \033[36m{merged_link}\033[0m", flush=True)
                results[platform]["archive_hits"] = [merged_link]
                
            elapsed = time.time() - start_time_p2
            eta = int((elapsed / completed_p2) * (total_p2 - completed_p2)) if completed_p2 > 0 else 0
            pct = (completed_p2 / total_p2) * 100
            filled = int(40 * completed_p2 // total_p2)
            bar = '▓' * filled + '░' * (40 - filled)
            spin = spinner[completed_p2 % len(spinner)]
            
            sys.stdout.write(f"\r\033[K\033[36m{spin} ARCHIVING:\033[0m \033[90m{bar}\033[0m {pct:.1f}% | ETA: {eta}s | TARGET: {platform:<15}")
            sys.stdout.flush()
            time.sleep(0.01) # Slight visual delay for UI pacing
            
        sys.stdout.write('\r\033[K\n')
        sys.stdout.flush()
        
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
