print("CORE_DEBUG: Interpreter started.", flush=True)
import argparse
import logging
from datetime import datetime
import os
import sys
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Import classes from other modules
from core.scraper import SocialScraper
from core.cache_hunter import CacheHunter
from analysis.graph_engine import GraphEngine
from reporting.exporter import Exporter
from reporting.visualizer import Visualizer

# Setup Forensic Logging
class ForensicFormatter(logging.Formatter):
    def format(self, record):
        # Use forensic timestamp (UTC)
        record.asctime = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] + 'Z'
        return super().format(record)

logger = logging.getLogger('OSINT_Forensics')
logger.setLevel(logging.INFO)
# Force output to stdout for Docker visibility
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.INFO)
formatter = ForensicFormatter('[%(asctime)s] %(levelname)s - %(message)s')
ch.setFormatter(formatter)
logger.addHandler(ch)
print("DEBUG: OSINT-Forensics Modules Loaded Successfully.", flush=True)

def setup_selenium():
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
    print("DEBUG: Main execution starting...", flush=True)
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
                scraper.capture_evidence(args.target)
            else:
                profile_data = {"target_url": args.target, "extracted": {"Username": args.target}}
            
            # 2. OSINT (Cache Hunter)
            hunter_report_json = cache_hunter.generate_report(args.target, is_url=is_url)
            cache_results = json.loads(hunter_report_json)
            
            # 3. Graph Engine
            graph_engine.identity_linking(cache_results)
            if not is_url:
                 # Link username data if it's a cross-platform search
                 graph_engine.identity_linking([profile_data])
                 
            centrality_data = graph_engine.analyze_clusters()
            
            # 4. Report (Visualizer & Exporter)
            network_map_path = visualizer.render_graph(graph_engine.graph, centrality_data)
            
            track_results = None
            if is_url:
                track_results = scraper.track_changes(args.target)
                
            exif = profile_data.get("extracted", {}).get("Exif_Data", "N/A")
            if exif in ["No Exif Metadata", "Extraction Failed", "N/A", "No Image URL"]:
                exif = "N/A"

            target_data = {
                "Target": args.target,
                "Type": "URL" if is_url else "Username",
                "Username/Title": profile_data.get("extracted", {}).get("Username", "N/A"),
                "Bio": profile_data.get("extracted", {}).get("Bio", "N/A"),
                "Location": str(profile_data.get("extracted", {}).get("Location_Activity_Patterns", "[]")),
                "Website Links": str(profile_data.get("extracted", {}).get("Website_Links", "[]")),
                "Exif": exif
            }
            exporter.generate_pdf(target_data, cache_results.get("Findings", {}), network_map_path, centrality_data, track_results)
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
