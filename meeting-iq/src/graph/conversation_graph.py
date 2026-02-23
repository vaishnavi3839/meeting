"""Build directed graph of speaker interactions using NetworkX."""

import networkx as nx
from typing import List, Dict, Optional, Tuple, Set
import logging
from dataclasses import dataclass
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ConversationGraph:
    """Conversation graph representation."""
    graph: nx.DiGraph
    speakers: List[str]
    edges: List[Tuple[str, str, Dict]]  # (from, to, attributes)
    nodes: List[Tuple[str, Dict]]  # (node, attributes)


class ConversationGraphBuilder:
    """Build directed graph of speaker interactions using NetworkX."""
    
    def __init__(self):
        """Initialize conversation graph builder."""
        logger.info("ConversationGraphBuilder initialized")
    
    def build_graph(
        self,
        transcript_with_speakers: Dict,  # TranscriptWithSpeakers-like dict
        time_window: float = 5.0  # Window for edge creation (seconds)
    ) -> ConversationGraph:
        """
        Build conversation graph from transcript.
        
        Args:
            transcript_with_speakers: Transcript with speaker information
            time_window: Time window for considering interactions (seconds)
            
        Returns:
            ConversationGraph object
        """
        segments = transcript_with_speakers.get("segments", [])
        speakers = transcript_with_speakers.get("speakers", [])
        
        # Create directed graph
        G = nx.DiGraph()
        
        # Add nodes (speakers)
        for speaker in speakers:
            G.add_node(speaker, speaker=speaker)
        
        if not segments:
            logger.warning("Empty transcript provided")
            return ConversationGraph(
                graph=G,
                speakers=speakers,
                edges=[],
                nodes=[(node, G.nodes[node]) for node in G.nodes()]
            )
        
        # Sort segments by start time
        sorted_segments = sorted(segments, key=lambda x: x.get("start", 0.0))
        
        # Build edges (interactions)
        edge_weights = {}  # (from, to) -> weight
        
        for i in range(len(sorted_segments)):
            current_seg = sorted_segments[i]
            current_speaker = current_seg.get("speaker")
            current_end = current_seg.get("end", 0.0)
            
            # Look ahead for responses within time window
            for j in range(i + 1, len(sorted_segments)):
                next_seg = sorted_segments[j]
                next_speaker = next_seg.get("speaker")
                next_start = next_seg.get("start", 0.0)
                
                # Skip if same speaker
                if current_speaker == next_speaker:
                    continue
                
                # Check if within time window
                time_gap = next_start - current_end
                if time_gap <= time_window and time_gap >= 0:
                    # Create or update edge
                    edge_key = (current_speaker, next_speaker)
                    if edge_key in edge_weights:
                        edge_weights[edge_key] += 1
                    else:
                        edge_weights[edge_key] = 1
                    
                    # Only consider first response within window
                    break
        
        # Add edges to graph
        for (from_speaker, to_speaker), weight in edge_weights.items():
            G.add_edge(
                from_speaker,
                to_speaker,
                weight=weight,
                interaction_count=weight
            )
        
        # Extract edges and nodes
        edges = [
            (u, v, G.edges[u, v])
            for u, v in G.edges()
        ]
        
        nodes = [
            (node, G.nodes[node])
            for node in G.nodes()
        ]
        
        logger.info(f"Built conversation graph with {len(nodes)} nodes and {len(edges)} edges")
        
        return ConversationGraph(
            graph=G,
            speakers=speakers,
            edges=edges,
            nodes=nodes
        )
    
    def get_graph_statistics(self, graph: ConversationGraph) -> Dict:
        """
        Get graph statistics.
        
        Args:
            graph: ConversationGraph object
            
        Returns:
            Dictionary with graph statistics
        """
        G = graph.graph
        
        stats = {
            "num_nodes": G.number_of_nodes(),
            "num_edges": G.number_of_edges(),
            "density": nx.density(G),
            "is_strongly_connected": nx.is_strongly_connected(G),
            "is_weakly_connected": nx.is_weakly_connected(G) if G.number_of_nodes() > 0 else False,
            "average_clustering": nx.average_clustering(G.to_undirected()) if G.number_of_nodes() > 1 else 0.0
        }
        
        # Component analysis
        if G.number_of_nodes() > 0:
            weak_components = list(nx.weakly_connected_components(G))
            stats["num_weakly_connected_components"] = len(weak_components)
            
            strong_components = list(nx.strongly_connected_components(G))
            stats["num_strongly_connected_components"] = len(strong_components)
        else:
            stats["num_weakly_connected_components"] = 0
            stats["num_strongly_connected_components"] = 0
        
        return stats
    
    def visualize_graph(
        self,
        graph: ConversationGraph,
        layout: str = "spring",
        save_path: Optional[str] = None
    ):
        """
        Visualize conversation graph.
        
        Args:
            graph: ConversationGraph object
            layout: Layout algorithm ('spring', 'circular', 'kamada_kawai')
            save_path: Optional path to save visualization
            
        Returns:
            Matplotlib figure or None if saved
        """
        try:
            import matplotlib.pyplot as plt
            
            G = graph.graph
            
            if G.number_of_nodes() == 0:
                logger.warning("Cannot visualize empty graph")
                return None
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Choose layout
            if layout == "spring":
                pos = nx.spring_layout(G, k=1, iterations=50)
            elif layout == "circular":
                pos = nx.circular_layout(G)
            elif layout == "kamada_kawai":
                try:
                    pos = nx.kamada_kawai_layout(G)
                except:
                    pos = nx.spring_layout(G)
            else:
                pos = nx.spring_layout(G)
            
            # Draw nodes
            nx.draw_networkx_nodes(
                G,
                pos,
                node_color='lightblue',
                node_size=2000,
                alpha=0.9,
                ax=ax
            )
            
            # Draw edges with weights
            edges = G.edges()
            weights = [G[u][v].get('weight', 1) for u, v in edges]
            
            nx.draw_networkx_edges(
                G,
                pos,
                width=[w * 0.5 for w in weights],
                alpha=0.6,
                edge_color='gray',
                arrows=True,
                arrowsize=20,
                arrowstyle='->',
                ax=ax
            )
            
            # Draw labels
            nx.draw_networkx_labels(
                G,
                pos,
                font_size=10,
                font_weight='bold',
                ax=ax
            )
            
            # Draw edge labels (weights)
            edge_labels = {(u, v): G[u][v].get('weight', 1) for u, v in edges}
            nx.draw_networkx_edge_labels(
                G,
                pos,
                edge_labels,
                font_size=8,
                ax=ax
            )
            
            ax.set_title("Conversation Network Graph", fontsize=16, fontweight='bold')
            ax.axis('off')
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                plt.close()
                logger.info(f"Graph visualization saved to {save_path}")
                return None
            else:
                return fig
                
        except ImportError:
            logger.warning("Matplotlib not available for visualization")
            return None
        except Exception as e:
            logger.error(f"Graph visualization failed: {str(e)}")
            return None
