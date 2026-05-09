# Interpreter started
import argparse
import logging
from datetime import datetime
import os
import sys
import json
# Selenium imports moved inside setup_selenium for better Docker startup visibility

# Import classes from other modules
from core.scraper import SocialScraper
from core.cache_hunter import CacheHunter
from analysis.graph_engine import GraphEngine
from reporting.exporter import Exporter
from reporting.visualizer import Visualizer
from core.database import ForensicDatabase

# Setup Forensic Logging
class ForensicFormatter(logging.Formatter):
    def format(self, record):
        # Use forensic timestamp (UTC)
        record.asctime = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] + 'Z'
        return super().format(record)

logger = logging.getLogger('OSINT_Forensics')
logger.setLevel(logging.WARNING)
# Force output to stdout for Docker visibility
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.WARNING)
formatter = ForensicFormatter('[%(asctime)s] %(levelname)s - %(message)s')
ch.setFormatter(formatter)
logger.addHandler(ch)
# Modules loaded

def setup_selenium():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    
    logger.info("Initializing Selenium WebDriver")
    chrome_options = Options()
    # Required for Docker environment
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # Check if chromium binary exists, which it does in our docker container
    chrome_options.binary_location = "/usr/bin/chromium"
    
    driver = webdriver.Chrome(options=chrome_options)
    logger.info("Selenium WebDriver initialized successfully")
    return driver

def main():
    parser = argparse.ArgumentParser(description="Advanced Digital Forensics & OSINT Investigation Tool")
    parser.add_argument("--target", required=True, help="Target URL or Username")
    parser.add_argument("--mode", required=True, choices=['archive', 'osint', 'graph', 'report', 'full'], help="Execution mode")
    
    args = parser.parse_args()
    
    logger.info(f"Starting OSINT Investigation. Target: {args.target}, Mode: {args.mode}")
    
    # Verify evidence directory
    evidence_dir = os.environ.get('EVIDENCE_DIR', './evidence')
    if not os.path.exists(evidence_dir):
        os.makedirs(evidence_dir)
        logger.info(f"Created evidence directory at {evidence_dir}")
    else:
        logger.info(f"Using evidence directory at {evidence_dir}")
    
    # Initialize classes from other modules
    logger.info("Initializing analysis and reporting modules...")
    scraper = SocialScraper()
    cache_hunter = CacheHunter()
    graph_engine = GraphEngine()
    exporter = Exporter()
    visualizer = Visualizer()
    db = ForensicDatabase()
    
    # Run Selenium
    driver = None
    try:
        driver = setup_selenium()
        
        if args.mode == 'full':
            logger.info(f"Running full investigation on target: {args.target}")
            
            is_url = args.target.startswith("http")
            
            # 1. Scrape
            profile_data = {}
            if is_url:
                profile_data = scraper.extract_profile(args.target)
                evidence = scraper.capture_evidence(args.target)
                if evidence:
                    db.log_event("ARCHIVE", evidence["url"], evidence["screenshot_hash"])
            else:
                profile_data = {"target_url": args.target, "extracted": {"Username": args.target}}
            
            # 2. OSINT (Cache Hunter)
            hunter_report_json = cache_hunter.generate_report(args.target, is_url=is_url)
            cache_results = json.loads(hunter_report_json)
            
            # Log discoveries to Forensic Database
            if "Findings" in cache_results and "Cross_Platform_Presence" in cache_results["Findings"]:
                presence = cache_results["Findings"]["Cross_Platform_Presence"]
                for plat, data in presence.items():
                    if data.get("status") == "Found":
                        db.log_event("SEARCH", data["url"], "Identity Verified")
                    elif data.get("status") == "Ghost Profile Recovered":
                        db.log_event("RECOVER", data["url"], "Archive Recovery")
            
            # Scrape found profiles to get metadata for Username targets
            scraper_results = []
            if not is_url:
                count = 0
                if isinstance(cache_results, dict) and "Findings" in cache_results and "Cross_Platform_Presence" in cache_results["Findings"]:
                    for platform, data in cache_results["Findings"]["Cross_Platform_Presence"].items():
                        if data.get("status") in ["Found", "Potential Hit (Bot Protected)", "Ghost Profile Recovered"]:
                            url = data.get("url")
                            if data.get("status") == "Ghost Profile Recovered" and data.get("needs_dynamic_scrape") and data.get("snapshots"):
                                url = data["snapshots"][0].get("url")
                            if url:
                                p_data = scraper.extract_profile(url)
                                if p_data:
                                    scraper_results.append(p_data)
                                    evidence = scraper.capture_evidence(url)
                                    if evidence:
                                        db.log_event("ARCHIVE", evidence["url"], evidence["screenshot_hash"])
                                    count += 1
                                    if count >= 3:
                                        break
                                        
            # 3. Graph Engine
            graph_engine.identity_linking(cache_results)
            if not is_url and scraper_results:
                 graph_engine.identity_linking(scraper_results)
                 
            centrality_data = graph_engine.analyze_clusters()
            
            # 4. Report (Visualizer & Exporter)
            network_map_path = visualizer.render_graph(graph_engine.graph, centrality_data)
            
            track_results = None
            if is_url:
                track_results = scraper.track_changes(args.target)
                
            bio = "Data Not Publicly Available"
            location = "Data Not Publicly Available"
            websites = "Data Not Publicly Available"
            exif = "Data Not Publicly Available"
            
            if is_url:
                ext = profile_data.get("extracted", {})
                bio = ext.get("Bio") or "Data Not Publicly Available"
                location = ext.get("Location_Activity_Patterns") or "Data Not Publicly Available"
                websites = ext.get("Website_Links") or "Data Not Publicly Available"
                exif_data = ext.get("Exif_Data")
                if exif_data and exif_data not in ["No Exif Metadata", "Extraction Failed", "N/A", "No Image URL"]:
                    exif = exif_data
            else:
                for profile in scraper_results:
                    ext = profile.get("extracted", {})
                    if bio == "Data Not Publicly Available" and ext.get("Bio"):
                        bio = ext["Bio"]
                    if location == "Data Not Publicly Available" and ext.get("Location_Activity_Patterns"):
                        location = str(ext["Location_Activity_Patterns"])
                    if websites == "Data Not Publicly Available" and ext.get("Website_Links"):
                        websites = str(ext["Website_Links"])
                    if exif == "Data Not Publicly Available" and ext.get("Exif_Data") not in ["No Exif Metadata", "Extraction Failed", "N/A", "No Image URL", None]:
                        exif = ext["Exif_Data"]
            
            archival_links = []
            if is_url:
                from core.archiving import generate_archive_links
                archival_links = list(generate_archive_links(args.target).values())
            else:
                if isinstance(cache_results, dict) and "Findings" in cache_results and "Cross_Platform_Presence" in cache_results["Findings"]:
                    for platform, data in cache_results["Findings"]["Cross_Platform_Presence"].items():
                        if "timeline" in data and "Latest" in data["timeline"]:
                            archival_links.append(data["timeline"]["Latest"].get("url"))
                        elif "snapshots" in data and data["snapshots"]:
                            snap = data["snapshots"][0]
                            ts = snap.get("timestamp", "")
                            orig = snap.get("original", "")
                            if ts and orig:
                                archival_links.append(f"http://web.archive.org/web/{ts}/{orig}")

            Master_Metadata = {
                "Target": args.target,
                "Type": "URL" if is_url else "Username",
                "Username/Title": profile_data.get("extracted", {}).get("Username", args.target) if is_url else args.target,
                "Bio": bio,
                "Location": str(location),
                "Website Links": str(websites),
                "Exif": exif,
                "Archival Links": str(archival_links) if archival_links else "Data Not Publicly Available"
            }
            exporter.generate_pdf(Master_Metadata, cache_results.get("Findings", {}), network_map_path, centrality_data, track_results)
            logger.info("Full pipeline execution completed successfully.")
        else:
            logger.info(f"Running specific mode: {args.mode} on target: {args.target}")
            # Add mode specific logic here
            
    except Exception as e:
        logger.error(f"Error during execution: {e}")
    finally:
        if driver:
            logger.info("Shutting down Selenium WebDriver")
            driver.quit()
        logger.info("OSINT Investigation concluded.")

if __name__ == "__main__":
    main()
