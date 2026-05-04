import networkx as nx
import logging
import pickle
import os
from datetime import datetime

logger = logging.getLogger('OSINT_Forensics')

class GraphEngine:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.evidence_dir = os.environ.get('EVIDENCE_DIR', './evidence')
        if not os.path.exists(self.evidence_dir):
            os.makedirs(self.evidence_dir)

    def build_network(self, data_list):
        """
        Accepts a list of connections and maps them as Nodes and Edges in a Directed Graph.
        Expected format: [{'source': 'User A', 'target': 'User B', 'type': 'follows'}, ...]
        """
        logger.info(f"Building network with {len(data_list)} connections...")
        for item in data_list:
            source = item.get('source')
            target = item.get('target')
            rel_type = item.get('type', 'connected_to')
            weight = item.get('weight', 1.0)
            
            if source and target:
                self.graph.add_node(source)
                self.graph.add_node(target)
                self.graph.add_edge(source, target, relationship=rel_type, weight=weight)
                
        logger.info(f"Network built. Total Nodes: {self.graph.number_of_nodes()}, Total Edges: {self.graph.number_of_edges()}")

    def analyze_clusters(self):
        """
        Calculates Degree Centrality and Betweenness Centrality to detect clusters or key nodes.
        """
        if self.graph.number_of_nodes() == 0:
            logger.warning("Graph is empty. Cannot analyze clusters.")
            return {}

        logger.info("Analyzing network clusters and key nodes...")
        
        try:
            n = self.graph.number_of_nodes()
            if n > 1:
                deg_centrality = {node: self.graph.to_undirected().degree(node) / (n - 1) for node in self.graph.nodes()}
            else:
                deg_centrality = {node: 0.0 for node in self.graph.nodes()}
                
            bet_centrality = nx.betweenness_centrality(self.graph.to_undirected())
            
            # Determine top nodes for reporting
            sorted_degree = sorted(deg_centrality.items(), key=lambda x: x[1], reverse=True)
            sorted_betweenness = sorted(bet_centrality.items(), key=lambda x: x[1], reverse=True)
            
            analysis_results = {
                "degree_centrality": deg_centrality,
                "betweenness_centrality": bet_centrality,
                "top_influencers": sorted_degree[:5],
                "key_bridges": sorted_betweenness[:5]
            }
            
            logger.info("Cluster analysis complete.")
            return analysis_results
        except Exception as e:
            logger.error(f"Error during cluster analysis: {e}")
            return {}

    def identity_linking(self, results):
        """
        Creates a 'Strong Link' edge between nodes if the same username or bio-link 
        is found across different platforms.
        """
        logger.info("Running cross-platform identity linking...")
        
        # Handle dictionary format (e.g. from CacheHunter cross_platform_search)
        if isinstance(results, dict):
            # Parse Cross Platform Presence
            if "Cross_Platform_Presence" in results:
                platforms_data = results["Cross_Platform_Presence"]
            elif "Findings" in results and "Cross_Platform_Presence" in results["Findings"]:
                platforms_data = results["Findings"]["Cross_Platform_Presence"]
            else:
                platforms_data = results # direct dictionary
                
            target_name = results.get("Target", "Seed Node") if isinstance(results, dict) else "Seed Node"
            self.graph.add_node(target_name, platform="Seed Node")

            nodes = []
            for platform, data in platforms_data.items():
                if isinstance(data, dict) and data.get("status") in ["Found", "Potential Hit (Bot Protected)"]:
                    url = data.get("url")
                    if url:
                        self.graph.add_node(url, platform=platform)
                        nodes.append(url)
                        self.graph.add_edge(target_name, url, relationship="Identity Link", weight=10.0)
            
            # Link only if a direct link to another platform was found
            for platform, data in platforms_data.items():
                if isinstance(data, dict) and data.get("status") in ["Found", "Potential Hit (Bot Protected)"]:
                    src_url = data.get("url")
                    direct_links = data.get("direct_links", [])
                    for tgt_platform, tgt_data in platforms_data.items():
                        if platform != tgt_platform and isinstance(tgt_data, dict) and tgt_data.get("status") == "Found":
                            tgt_url = tgt_data.get("url")
                            tgt_domain = tgt_url.split('/')[2].replace('www.', '') if tgt_url else ""
                            if tgt_domain and tgt_domain in direct_links:
                                self.graph.add_edge(src_url, tgt_url, relationship="Verified Connection", weight=10.0)
                    
        # Handle list format (e.g. from SocialScraper extract_profile)
        elif isinstance(results, list):
            usernames_map = {}
            bio_links_map = {}
            
            for profile in results:
                extracted = profile.get("extracted", {})
                url = profile.get("target_url")
                if not url:
                    continue
                    
                uname = extracted.get("Username")
                if uname:
                    usernames_map.setdefault(uname, []).append(url)
                    
                bio = extracted.get("Bio")
                # Look for links in bio or treat identical bios as matches
                if bio:
                    bio_links_map.setdefault(bio, []).append(url)
                    
                    import re
                    mentions = re.findall(r'@[\w\.]+', bio)
                    for mention in mentions:
                        self.graph.add_node(mention, platform="Mentioned User")
                        self.graph.add_edge(url, mention, relationship="Mention", weight=5.0)
                    
            # Link identical usernames
            for uname, urls in usernames_map.items():
                if len(urls) > 1:
                    for i in range(len(urls)):
                        for j in range(i + 1, len(urls)):
                            self.graph.add_edge(urls[i], urls[j], relationship="Strong Link", match_type="Username", weight=8.0)
                            
            # Link identical bios
            for bio, urls in bio_links_map.items():
                if len(urls) > 1:
                    for i in range(len(urls)):
                        for j in range(i + 1, len(urls)):
                            self.graph.add_edge(urls[i], urls[j], relationship="Strong Link", match_type="Bio", weight=9.0)

            # Link explicit website links from scraper
            for profile in results:
                extracted = profile.get("extracted", {})
                src_url = profile.get("target_url")
                website_links = extracted.get("Website_Links", [])
                for link in website_links:
                    self.graph.add_node(link, platform="External Website")
                    self.graph.add_edge(src_url, link, relationship="Bio Link", weight=8.0)

        logger.info("Identity linking processing finished.")

    def save_state(self, filename="graph_state.gpickle"):
        """
        Save the graph's internal state so matplotlib can render it in the next phase.
        """
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        actual_filename = f"network_{timestamp}_{filename}"
        filepath = os.path.join(self.evidence_dir, actual_filename)
        
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(self.graph, f, pickle.HIGHEST_PROTOCOL)
            logger.info(f"Network graph state successfully saved to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Failed to save graph state: {e}")
            return None
