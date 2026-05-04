import os
import pandas as pd
from fpdf import FPDF
import logging
from datetime import datetime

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
        
        import ast
        for key, value in target_summary.items():
            if not value or value == "N/A" or value == "None" or value == "[]" or value == "{}":
                pdf.multi_cell(0, 8, f"{key}: [Redacted] or No Public Data")
                continue
            
            try:
                # Format Python dictionary/list into a clean bulleted list
                if isinstance(value, str) and (value.startswith('[') or value.startswith('{')):
                    parsed_val = ast.literal_eval(value)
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
                
            safe_val = self._safe_text(value)
            # Use multi_cell to handle layout constraints with long-form data
            pdf.multi_cell(0, 8, f"{key}: {safe_val}")
        pdf.ln(10)
        
        # 3. List of Linked Accounts & Cache URLs
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "2. Linked Accounts & Cache Metadata", 0, 1, 'L')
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
        
        # 3. Content Change Analysis
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "3. Content Change Analysis", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        
        if track_results:
            status = track_results.get("status", "")
            if "No previous snapshot" in status:
                pdf.multi_cell(0, 6, "Initial forensic baseline established. Snapshot stored for future version comparison.")
            elif status == "Changes Detected":
                pdf.multi_cell(0, 6, f"Changes detected! Found {track_results.get('changes_count', 0)} edited/deleted lines.")
                diff_file = track_results.get("diff_file")
                if diff_file and os.path.exists(diff_file):
                    with open(diff_file, 'r', encoding='utf-8') as df:
                        diff_text = df.read(2000) # Read first 2000 chars to avoid breaking PDF
                        if len(diff_text) == 2000:
                            diff_text += "...\n[Diff Truncated]"
                        pdf.set_font("Courier", '', 9)
                        pdf.multi_cell(0, 5, self._safe_text(diff_text))
                    pdf.set_font("Arial", '', 11)
            else:
                pdf.multi_cell(0, 6, "No changes detected since last scan.")
        else:
            pdf.multi_cell(0, 6, "Tracking not performed or unavailable.")
        pdf.ln(10)

        # 4. Network Relationship Map Image
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "4. Network Relationship Map", 0, 1, 'L')
        if network_map_path and os.path.exists(network_map_path):
            pdf.image(network_map_path, x=10, y=30, w=190)
        else:
            pdf.set_font("Arial", 'I', 12)
            pdf.cell(0, 10, "Network map image not generated or missing.", 0, 1, 'L')
        
        # 5. Conclusion Section Summarizing Key Nodes
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "5. Conclusion & Key Node Analysis", 0, 1, 'L')
        pdf.set_font("Arial", '', 12)
        pdf.multi_cell(0, 8, "Based on algorithmic analysis (Degree and Betweenness Centrality), the following entities have been identified as primary suspects or core hubs within the network structure:")
        pdf.ln(5)
        
        if centrality_data and "top_influencers" in centrality_data:
            for node, score in centrality_data["top_influencers"]:
                safe_node = self._safe_text(node)
                pdf.multi_cell(0, 8, f"- {safe_node} ($C_d = {score:.4f}$)")
        else:
            pdf.multi_cell(0, 8, "Insufficient network data for cluster analysis.")
            
        # 6. Chain of Custody (Digital Evidence Hashes)
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "6. Chain of Custody (Digital Evidence Hashes)", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        
        import hashlib
        import glob
        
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
        
        # 7. OSINT Platform Coverage
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "7. OSINT Platform Coverage", 0, 1, 'L')
        pdf.set_font("Arial", 'B', 10)
        
        # Table Header
        pdf.cell(40, 8, "Platform", border=1)
        pdf.cell(110, 8, "Tested URL", border=1)
        pdf.cell(40, 8, "Status", border=1, ln=1)
        
        pdf.set_font("Arial", '', 9)
        from core.platforms import PLATFORM_CONFIG
        
        platform_data = cache_results.get("Cross_Platform_Presence", {}) if isinstance(cache_results, dict) else {}
        
        for platform_name, config in PLATFORM_CONFIG.items():
            if platform_name in platform_data:
                status = platform_data[platform_name].get("status", "Unknown")
                url = platform_data[platform_name].get("url", "N/A")
            else:
                status = "Not Checked"
                url = config.get("url", "")
                
            pdf.cell(40, 8, self._safe_text(platform_name), border=1)
            safe_url = self._safe_text(url)
            if len(safe_url) > 60:
                safe_url = safe_url[:57] + "..."
            pdf.cell(110, 8, safe_url, border=1)
            pdf.cell(40, 8, self._safe_text(status), border=1, ln=1)
        
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        pdf_path = os.path.join(self.evidence_dir, f"Forensic_Report_{timestamp}.pdf")
        
        try:
            pdf.output(pdf_path)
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
