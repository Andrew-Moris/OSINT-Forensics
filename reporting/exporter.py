import os
import pandas as pd
from fpdf import FPDF
import logging
from datetime import datetime
import ast
import hashlib
import glob
import re
from collections import Counter
from urllib.parse import urlparse
from core.platforms import PLATFORM_CONFIG

logger = logging.getLogger('OSINT_Forensics')

class ForensicsPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Advanced Digital Forensics & OSINT Investigation Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

class Exporter:
    def __init__(self):
        self.evidence_dir = os.environ.get('EVIDENCE_DIR', './evidence')
        if not os.path.exists(self.evidence_dir):
            os.makedirs(self.evidence_dir)

    def _safe_text(self, text):
        """Sanitize text to prevent FPDF latin-1 encoding errors on long-form OSINT data."""
        if text is None:
            return ""
        return str(text).encode('latin-1', 'replace').decode('latin-1')

    def generate_pdf(self, target_summary, cache_results, network_map_path, centrality_data, track_results=None):
        logger.info("Generating professional Forensic Investigation PDF report...")
        pdf = ForensicsPDF()
        pdf.add_page()
        
        # 1. Title Page & Execution Timestamp
        pdf.set_font("Arial", 'B', 22)
        pdf.cell(0, 20, "Forensic Intelligence Report", 0, 1, 'C')
        pdf.set_font("Arial", 'I', 12)
        utc_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
        pdf.cell(0, 10, f"Execution Timestamp: {utc_time}", 0, 1, 'C')
        pdf.ln(15)
        
        # 2. Target Summary
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "1. Target Summary", 0, 1, 'L')
        pdf.set_font("Arial", '', 12)
        
        for key, value in target_summary.items():
            if key in ["Bio", "Exif", "Location", "Website Links", "Archival Links"]:
                continue
                
            display_value = value
            if key == "Type" and value == "Username":
                display_value = "Username Searching"
                
            if not display_value or display_value == "N/A" or display_value == "None" or display_value == "[]" or display_value == "{}":
                pdf.multi_cell(0, 8, f"{key}: Data Not Publicly Available")
                continue
            
            try:
                # Format Python dictionary/list into a clean bulleted list
                if isinstance(display_value, str) and (display_value.startswith('[') or display_value.startswith('{')):
                    parsed_val = ast.literal_eval(display_value)
                    pdf.multi_cell(0, 8, f"{key}:")
                    if isinstance(parsed_val, list):
                        for item in parsed_val:
                            pdf.multi_cell(0, 8, f"    - {self._safe_text(item)}")
                    elif isinstance(parsed_val, dict):
                        for k, v in parsed_val.items():
                            pdf.multi_cell(0, 8, f"    - {self._safe_text(k)}: {self._safe_text(v)}")
                    continue
            except (SyntaxError, ValueError):
                pass
                
            safe_val = self._safe_text(display_value)
            # Use multi_cell to handle layout constraints with long-form data
            pdf.multi_cell(0, 8, f"{key}: {safe_val}")
            
        pdf.ln(10)
        
        # 2. Scope of Investigation (OSINT Platform Coverage)
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "2. Scope of Investigation (OSINT Platform Coverage)", 0, 1, 'L')
        pdf.set_font("Arial", 'B', 10)
        
        pdf.cell(50, 8, "Platform", border=1)
        pdf.cell(90, 8, "Tested URL", border=1)
        pdf.cell(50, 8, "Status", border=1, ln=1)
        
        pdf.set_font("Arial", '', 9)
        platform_data = cache_results.get("Cross_Platform_Presence", {}) if isinstance(cache_results, dict) else {}
        
        for platform_name, config in PLATFORM_CONFIG.items():
            if platform_name in platform_data:
                status = platform_data[platform_name].get("status", "Unknown")
                if status == "Ghost Profile Recovered":
                    status = "Archive Profile Found"
                url = platform_data[platform_name].get("url", "N/A")
            else:
                status = "Not Checked"
                url = config.get("url", "")
                
            pdf.cell(50, 8, self._safe_text(platform_name), border=1)
            safe_url = self._safe_text(url)
            pdf.cell(90, 8, safe_url, border=1)
            pdf.cell(50, 8, self._safe_text(status), border=1, ln=1)
        pdf.ln(10)
        
        # 3. List of Linked Accounts & Cache Metadata
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "3. Linked Accounts & Cache Metadata", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        
        found_links = False
        if isinstance(cache_results, dict):
            if "Cross_Platform_Presence" in cache_results:
                for platform, data in cache_results["Cross_Platform_Presence"].items():
                    status = data.get("status", "Unknown")
                    if status == "Found" or status == "Potential Hit (Bot Protected)":
                        safe_url = self._safe_text(data.get("url", "N/A"))
                        pdf.multi_cell(0, 6, f"[+] {platform}: {safe_url}")
                        found_links = True
            if "Search_Engine_Cache" in cache_results:
                for cache_type, data in cache_results["Search_Engine_Cache"].items():
                    if data.get("available") == True:
                        safe_url = self._safe_text(data.get("url", "N/A"))
                        pdf.multi_cell(0, 6, f"[+] {cache_type}: {safe_url}")
                        found_links = True
        
        if not found_links:
            pdf.multi_cell(0, 6, "No linked accounts discovered.")
        pdf.ln(10)
        
        # 4. Content Change Analysis
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "4. Content Change Analysis", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        
        archive_found = False
        if isinstance(cache_results, dict) and "Cross_Platform_Presence" in cache_results:
            has_archives = False
            for platform, data in cache_results["Cross_Platform_Presence"].items():
                if data.get("status") in ["Found", "Potential Hit (Bot Protected)"] and data.get("snapshots"):
                    if not has_archives:
                        pdf.multi_cell(0, 6, "Wayback Machine Discovery Links:")
                        has_archives = True
                    first_snap = data["snapshots"][0]
                    ts = first_snap.get("timestamp", "Unknown")
                    orig = first_snap.get("original", "")
                    link = f"http://web.archive.org/web/{ts}/{orig}" if ts != "Unknown" else "N/A"
                    pdf.multi_cell(0, 6, f"  * {platform}: {link} (Date: {ts})")
                    archive_found = True
                    
                if data.get("status") == "Ghost Profile Recovered" and data.get("snapshots"):
                    first_snap = data["snapshots"][0]
                    ts = first_snap.get("timestamp", "Unknown")
                    orig = first_snap.get("original", "")
                    link = f"http://web.archive.org/web/{ts}/{orig}" if ts != "Unknown" else "N/A"
                    pdf.multi_cell(0, 6, f"[RECOVERED] Platform: {platform} | Evidence Date: {ts} | Archive URL: {link}")
                    archive_found = True
                
                if "timeline" in data and data["timeline"]:
                    timeline = data["timeline"]
                    if "Earliest" in timeline:
                        earliest = timeline["Earliest"]
                        ts = earliest.get("timestamp", "Unknown")
                        link = earliest.get("url", "N/A")
                        pdf.multi_cell(0, 6, f"[RECOVERED] Platform: {platform} (Earliest) | Evidence Date: {ts} | Archive URL: {link}")
                        archive_found = True
                    if "Latest" in timeline:
                        latest = timeline["Latest"]
                        ts = latest.get("timestamp", "Unknown")
                        link = latest.get("url", "N/A")
                        if timeline.get("Earliest", {}).get("timestamp") != ts:
                            pdf.multi_cell(0, 6, f"[RECOVERED] Platform: {platform} (Latest) | Evidence Date: {ts} | Archive URL: {link}")
                            archive_found = True

                if "archive_hits" in data and data["archive_hits"]:
                    for hit_link in data["archive_hits"]:
                        status_prefix = "[RECOVERED]" if data.get("status") == "Ghost Profile Recovered" else "[ARCHIVE FOUND]"
                        # We use 'Unknown' for date since fallback tools don't inherently provide a timestamp in the URL like Wayback
                        pdf.multi_cell(0, 6, f"{status_prefix} Platform: {platform} | Archive URL: {hit_link}")
                        archive_found = True

        if track_results:
            status = track_results.get("status", "")
            if "No previous snapshot" in status:
                pdf.multi_cell(0, 6, "Initial forensic baseline established. Snapshot stored for future version comparison.")
            elif status == "Changes Detected":
                pdf.multi_cell(0, 6, f"Changes detected! Found {track_results.get('changes_count', 0)} edited/deleted lines.")
                diff_file = track_results.get("diff_file")
                if diff_file and os.path.exists(diff_file):
                    with open(diff_file, 'r', encoding='utf-8') as df:
                        diff_text = df.read(2000)
                        if len(diff_text) == 2000:
                            diff_text += "...\n[Diff Truncated]"
                        pdf.set_font("Courier", '', 9)
                        pdf.multi_cell(0, 5, self._safe_text(diff_text))
                    pdf.set_font("Arial", '', 11)
            else:
                pdf.multi_cell(0, 6, "No changes detected since last scan.")
        else:
            if not archive_found:
                pdf.multi_cell(0, 6, "Tracking not performed or unavailable.")
        pdf.ln(10)

        # 5. Network Relationship Map Image
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "5. Network Relationship Map", 0, 1, 'L')
        
        pdf.set_font("Arial", 'I', 11)
        pdf.cell(0, 8, "Graph Details:", 0, 1, 'L')
        pdf.set_font("Arial", '', 10)
        pdf.cell(0, 6, "- Red Nodes: Primary Hubs", 0, 1, 'L')
        pdf.cell(0, 6, "- Dashed Edges: Mentions/Interactions", 0, 1, 'L')
        pdf.ln(10)
        
        network_map_hash = None
        if network_map_path and os.path.exists(network_map_path):
            with open(network_map_path, "rb") as f_obj:
                network_map_hash = hashlib.md5(f_obj.read()).hexdigest()
            pdf.image(network_map_path, w=185)
            
            # Create standalone Network Map MD5 file
            map_md5_filename = f"Network_Map_Hash_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.md5"
            with open(os.path.join(self.evidence_dir, map_md5_filename), "w") as map_md5:
                map_md5.write(network_map_hash)
                
            os.remove(network_map_path)
        else:
            pdf.set_font("Arial", 'I', 12)
            pdf.cell(0, 10, "Network map image not generated or missing.", 0, 1, 'L')
        
        # 6. Conclusion & Intelligence Enrichment
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "6. Conclusion & Intelligence Enrichment", 0, 1, 'L')
        pdf.set_font("Arial", '', 12)
        pdf.multi_cell(0, 8, "Based on algorithmic analysis (Degree and Betweenness Centrality), the following entities have been identified as primary suspects or core hubs within the network structure:")
        pdf.ln(5)
        
        if centrality_data and "top_influencers" in centrality_data:
            has_valid = False
            for node, score in centrality_data["top_influencers"]:
                if score > 0:
                    safe_node = self._safe_text(node)
                    pdf.multi_cell(0, 8, f"- {safe_node}")
                    has_valid = True
            if not has_valid:
                pdf.multi_cell(0, 8, "No Key Nodes found with Centrality score > 0.")
        else:
            pdf.multi_cell(0, 8, "Insufficient network data for cluster analysis.")
            
        pdf.ln(5)
        top_domains = []
        if centrality_data and "top_influencers" in centrality_data:
            for node, score in centrality_data["top_influencers"]:
                if score > 0:
                    if node in PLATFORM_CONFIG:
                        url_template = PLATFORM_CONFIG[node].get("url", "")
                        domain = urlparse(url_template).netloc.replace("www.", "")
                        if domain: top_domains.append(domain)
                    elif str(node).startswith("http"):
                        domain = urlparse(str(node)).netloc.replace("www.", "")
                        if domain: top_domains.append(domain)
                    else:
                        top_domains.append(str(node))
        
        unique_domains = []
        for d in top_domains:
            if d not in unique_domains:
                unique_domains.append(d)
        unique_domains = unique_domains[:3]
                    
        bio = target_summary.get("Bio", "")
        keywords = []
        if isinstance(bio, str) and bio and bio not in ["N/A", "None", "[Redacted] or No Public Data"]:
            words = re.findall(r'\b[A-Za-z]{5,}\b', bio.lower())
            counter = Counter(words)
            keywords = [word for word, count in counter.most_common(5)]
            
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 8, "Top 3 Discovered Domains (From Centrality Hubs):", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        if unique_domains:
            for d in unique_domains:
                pdf.cell(0, 6, f"- {d}", 0, 1, 'L')
        else:
            pdf.cell(0, 6, "- None identified", 0, 1, 'L')
            
        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 8, "Common Bio Keywords:", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        if keywords:
            pdf.cell(0, 6, f"- {', '.join(keywords)}", 0, 1, 'L')
        else:
            pdf.cell(0, 6, "- None identified", 0, 1, 'L')
        pdf.ln(10)
            
        # 7. Chain of Custody (Digital Evidence Hashes)
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "7. Chain of Custody (Digital Evidence Hashes)", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        
        evidence_files = glob.glob(os.path.join(self.evidence_dir, "*"))
        for f in evidence_files:
            if os.path.isfile(f):
                filename = os.path.basename(f)
                if filename.endswith(".png") or filename.endswith(".jpg") or filename.endswith(".html") or filename.endswith(".csv"):
                    try:
                        with open(f, "rb") as file_obj:
                            file_hash = hashlib.md5(file_obj.read()).hexdigest()
                        pdf.multi_cell(0, 6, f"[MD5] {filename}: {file_hash}")
                    except Exception:
                        pass
        
        if network_map_hash:
            pdf.multi_cell(0, 6, f"[MD5] Network_Map_Embedded: {network_map_hash}")
            
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        
        # Generate an internal cryptographic signature of the report's core data
        report_data_string = f"{target_summary}{cache_results}{centrality_data}{timestamp}"
        internal_report_hash = hashlib.md5(report_data_string.encode('utf-8', errors='ignore')).hexdigest()
        
        pdf.multi_cell(0, 6, f"[MD5] Forensic_Report: {internal_report_hash}")
            
        pdf_path = os.path.join(self.evidence_dir, f"Forensic_Report_{timestamp}.pdf")
        
        try:
            pdf.output(pdf_path)
            
            # Calculate PDF hash and write standalone .md5 file
            with open(pdf_path, "rb") as f_pdf:
                pdf_hash = hashlib.md5(f_pdf.read()).hexdigest()
                
            pdf_md5_path = os.path.join(self.evidence_dir, f"Forensic_Report_{timestamp}.md5")
            with open(pdf_md5_path, "w") as f_pdf_md5:
                f_pdf_md5.write(pdf_hash)
                
            logger.info(f"Professional PDF Report generated successfully: {pdf_path}")
            
            return pdf_path
        except Exception as e:
            logger.error(f"Failed to generate PDF Report: {e}")
            return None

    def csv_dump(self, raw_data, filename="raw_evidence_dump.csv"):
        """
        Use pandas to export all raw connection data and metadata to a CSV file.
        raw_data: List of dictionaries representing connections/metadata.
        """
        logger.info("Exporting raw OSINT evidence to CSV format...")
        try:
            df = pd.DataFrame(raw_data)
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            actual_filename = f"{timestamp}_{filename}"
            csv_path = os.path.join(self.evidence_dir, actual_filename)
            
            df.to_csv(csv_path, index=False)
            logger.info(f"Raw data successfully exported to {csv_path}")
            return csv_path
        except Exception as e:
            logger.error(f"Failed to dump CSV data: {e}")
            return None
