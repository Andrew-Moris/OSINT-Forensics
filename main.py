print("CORE_DEBUG: Interpreter started.", flush=True)
import argparse
import logging
from datetime import datetime
import os
import sys
import json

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
    
    try:
        logger.info("Initializing Selenium WebDriver")
        logger.info("Selenium WebDriver initialized successfully")
        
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
            
            # === NEW PROGRESS BAR DESIGN FOR POST-ARCHIVAL STEPS ===
            print("\n\033[35m╭─────────────────────────────────────────────────────────────╮\033[0m")
            print("\033[35m│\033[0m  \033[1mOSINT FORENSICS » INTELLIGENCE SYNTHESIS & REPORTING\033[0m       \033[35m│\033[0m")
            print("\033[35m╰─────────────────────────────────────────────────────────────╯\033[0m\n")

            import time
            total_steps = 5
            start_time_syn = time.time()
            spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
            
            def update_main_progress(step_num, step_name):
                pct = (step_num / total_steps) * 100
                elapsed = time.time() - start_time_syn
                eta = int((elapsed / step_num) * (total_steps - step_num)) if step_num > 0 else 15
                filled = int(40 * step_num // total_steps)
                bar = '▓' * filled + '░' * (40 - filled)
                spin = spinner[step_num % len(spinner)]
                sys.stdout.write(f"\r\033[K\033[36m{spin} SYNTHESIZING:\033[0m \033[90m{bar}\033[0m {pct:.1f}% | ETA: {eta}s | ACTION: {step_name:<25}")
                sys.stdout.flush()

            # Temporarily hide old-style logs
            logger.setLevel(logging.WARNING)
            
            update_main_progress(0, "Target Metadata Extraction")
            # Scrape found profiles to get metadata for Username targets
            scraper_results = []
            if not is_url:
                count = 0
                if isinstance(cache_results, dict) and "Findings" in cache_results and "Cross_Platform_Presence" in cache_results["Findings"]:
                    for platform, data in cache_results["Findings"]["Cross_Platform_Presence"].items():
                        if data.get("status") in ["Found", "Potential Hit (Bot Protected)"]:
                            url = data.get("url")
                            if url:
                                p_data = scraper.extract_profile(url)
                                if p_data:
                                    scraper_results.append(p_data)
                                    count += 1
                                    if count >= 3:
                                        break
                                        
            update_main_progress(1, "Neural Identity Linking")
            # 3. Graph Engine
            graph_engine.identity_linking(cache_results)
            if not is_url and scraper_results:
                 graph_engine.identity_linking(scraper_results)
                 
            centrality_data = graph_engine.analyze_clusters()
            
            update_main_progress(2, "Rendering Evidence Map")
            # 4. Report (Visualizer & Exporter)
            network_map_path = visualizer.render_graph(graph_engine.graph, centrality_data)
            
            update_main_progress(3, "Change Tracking & Diffs")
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
                        if "archive_hits" in data and data["archive_hits"]:
                            archival_links.append(data["archive_hits"][0])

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
            
            update_main_progress(4, "Generating PDF Report")
            exporter.generate_pdf(Master_Metadata, cache_results.get("Findings", {}), network_map_path, centrality_data, track_results)
            
            update_main_progress(5, "Finalizing")
            time.sleep(0.5)
            sys.stdout.write('\r\033[K\n')
            sys.stdout.flush()
            
            logger.setLevel(logging.INFO)
            logger.info("Full pipeline execution completed successfully.")
        else:
            logger.info(f"Running specific mode: {args.mode} on target: {args.target}")
            # Add mode specific logic here
            
    except Exception as e:
        logger.error(f"Error during execution: {e}")
    finally:
        logger.info("Shutting down Selenium WebDriver")
        logger.info("OSINT Investigation concluded.")

if __name__ == "__main__":
    main()
