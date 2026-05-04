import os
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import logging
from datetime import datetime

logger = logging.getLogger('OSINT_Forensics')

class Visualizer:
    def __init__(self):
        self.evidence_dir = os.environ.get('EVIDENCE_DIR', './evidence')
        if not os.path.exists(self.evidence_dir):
            os.makedirs(self.evidence_dir)

    def render_graph(self, graph, centrality_data):
        """
        Renders the NetworkX graph using matplotlib.
        Colors high centrality nodes ('Key Suspects') in Red.
        Saves as network_map.png in /evidence.
        """
        logger.info("Visualizing network graph...")
        plt.figure(figsize=(14, 14), clear=True)
        
        # Calculate layout
        pos = nx.spring_layout(graph, k=2.5, iterations=75)
        
        # Determine key suspects based on degree centrality (top 3)
        key_suspects = []
        if centrality_data and "degree_centrality" in centrality_data:
            deg_cent = centrality_data["degree_centrality"]
            sorted_nodes = sorted(deg_cent.items(), key=lambda x: x[1], reverse=True)
            key_suspects = [node for node, score in sorted_nodes[:3]]
        
        node_colors = []
        node_sizes = []
        for node in graph.nodes():
            if node in key_suspects:
                node_colors.append('#ff4444') # Red for Key Suspects
                node_sizes.append(1200)
            else:
                node_colors.append('#88ccff') # Blue for others
                node_sizes.append(600)
                
        # Draw Nodes
        nx.draw_networkx_nodes(graph, pos, node_color=node_colors, node_size=node_sizes, alpha=0.9, edgecolors='black')
        
        # Draw Edges
        strong_edges = [(u, v) for (u, v, d) in graph.edges(data=True) if d.get('relationship') in ['Strong Link', 'Verified Connection']]
        mention_edges = [(u, v) for (u, v, d) in graph.edges(data=True) if d.get('relationship') == 'Mention']
        other_edges = [(u, v) for (u, v, d) in graph.edges(data=True) if d.get('relationship') not in ['Strong Link', 'Verified Connection', 'Mention']]
        
        nx.draw_networkx_edges(graph, pos, edgelist=strong_edges, edge_color='darkred', width=2.5, style='dashed')
        nx.draw_networkx_edges(graph, pos, edgelist=mention_edges, edge_color='orange', width=2.0, style='dotted')
        nx.draw_networkx_edges(graph, pos, edgelist=other_edges, edge_color='gray', width=1.0, alpha=0.6)
        
        # Draw Labels
        key_labels = {node: node for node in key_suspects}
        other_labels = {node: node for node in graph.nodes() if node not in key_suspects}
        
        nx.draw_networkx_labels(graph, pos, labels=key_labels, font_size=12, font_family="sans-serif", font_weight="bold")
        nx.draw_networkx_labels(graph, pos, labels=other_labels, font_size=7, font_family="sans-serif", alpha=0.8)
        
        plt.title("Advanced OSINT Analysis - Suspect Network Map", fontsize=18, fontweight='bold', pad=20)
        plt.axis('off')
        
        # Save output
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        output_path = os.path.join(self.evidence_dir, f"network_map_{timestamp}.png")
        
        # Required by specs: network_map.png
        generic_path = os.path.join(self.evidence_dir, "network_map.png")
        
        plt.savefig(output_path, format="PNG", bbox_inches='tight', dpi=300)
        plt.savefig(generic_path, format="PNG", bbox_inches='tight', dpi=300)
        plt.close()
        
        logger.info(f"Network map successfully rendered and saved to {generic_path}")
        return generic_path
