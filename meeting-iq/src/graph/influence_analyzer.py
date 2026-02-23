"""Calculate PageRank, betweenness centrality, in/out degree."""

import networkx as nx
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
import numpy as np

from .conversation_graph import ConversationGraph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class InfluenceMetrics:
    """Influence metrics for a speaker."""
    speaker: str
    pagerank: float
    betweenness_centrality: float
    in_degree: int
    out_degree: int
    in_degree_centrality: float
    out_degree_centrality: float
    closeness_centrality: float
    eigenvector_centrality: float


@dataclass
class InfluenceAnalysis:
    """Complete influence analysis."""
    metrics: List[InfluenceMetrics]
    most_influential: Optional[str]  # Speaker with highest PageRank
    most_central: Optional[str]  # Speaker with highest betweenness centrality
    most_active: Optional[str]  # Speaker with highest out-degree
    most_receptive: Optional[str]  # Speaker with highest in-degree


class InfluenceAnalyzer:
    """Calculate PageRank, betweenness centrality, in/out degree."""
    
    def __init__(self, damping_factor: float = 0.85):
        """
        Initialize influence analyzer.
        
        Args:
            damping_factor: PageRank damping factor (default: 0.85)
        """
        self.damping_factor = damping_factor
        logger.info(f"InfluenceAnalyzer initialized (damping={damping_factor})")
    
    def analyze_influence(self, conversation_graph: ConversationGraph) -> InfluenceAnalysis:
        """
        Analyze influence metrics for all speakers.
        
        Args:
            conversation_graph: ConversationGraph object
            
        Returns:
            InfluenceAnalysis object
        """
        G = conversation_graph.graph
        
        if G.number_of_nodes() == 0:
            logger.warning("Empty graph provided for influence analysis")
            return InfluenceAnalysis(
                metrics=[],
                most_influential=None,
                most_central=None,
                most_active=None,
                most_receptive=None
            )
        
        speakers = conversation_graph.speakers
        metrics_list = []
        
        # Calculate PageRank
        try:
            pagerank = nx.pagerank(G, alpha=self.damping_factor, weight='weight')
        except:
            pagerank = {speaker: 0.0 for speaker in speakers}
        
        # Calculate betweenness centrality
        try:
            betweenness = nx.betweenness_centrality(G, weight='weight')
        except:
            betweenness = {speaker: 0.0 for speaker in speakers}
        
        # Calculate in-degree and out-degree
        in_degrees = dict(G.in_degree(weight='weight'))
        out_degrees = dict(G.out_degree(weight='weight'))
        
        # Calculate degree centralities
        try:
            in_degree_centrality = nx.in_degree_centrality(G)
            out_degree_centrality = nx.out_degree_centrality(G)
        except:
            in_degree_centrality = {speaker: 0.0 for speaker in speakers}
            out_degree_centrality = {speaker: 0.0 for speaker in speakers}
        
        # Calculate closeness centrality
        try:
            closeness = nx.closeness_centrality(G, distance='weight')
        except:
            closeness = {speaker: 0.0 for speaker in speakers}
        
        # Calculate eigenvector centrality
        try:
            eigenvector = nx.eigenvector_centrality(G, max_iter=1000, weight='weight')
        except:
            eigenvector = {speaker: 0.0 for speaker in speakers}
        
        # Create metrics for each speaker
        for speaker in speakers:
            metric = InfluenceMetrics(
                speaker=speaker,
                pagerank=pagerank.get(speaker, 0.0),
                betweenness_centrality=betweenness.get(speaker, 0.0),
                in_degree=int(in_degrees.get(speaker, 0)),
                out_degree=int(out_degrees.get(speaker, 0)),
                in_degree_centrality=in_degree_centrality.get(speaker, 0.0),
                out_degree_centrality=out_degree_centrality.get(speaker, 0.0),
                closeness_centrality=closeness.get(speaker, 0.0),
                eigenvector_centrality=eigenvector.get(speaker, 0.0)
            )
            metrics_list.append(metric)
        
        # Find most influential speakers
        most_influential = max(metrics_list, key=lambda x: x.pagerank).speaker if metrics_list else None
        most_central = max(metrics_list, key=lambda x: x.betweenness_centrality).speaker if metrics_list else None
        most_active = max(metrics_list, key=lambda x: x.out_degree).speaker if metrics_list else None
        most_receptive = max(metrics_list, key=lambda x: x.in_degree).speaker if metrics_list else None
        
        analysis = InfluenceAnalysis(
            metrics=metrics_list,
            most_influential=most_influential,
            most_central=most_central,
            most_active=most_active,
            most_receptive=most_receptive
        )
        
        logger.info(f"Influence analysis complete. "
                   f"Most influential: {most_influential}, "
                   f"Most central: {most_central}, "
                   f"Most active: {most_active}")
        
        return analysis
    
    def get_top_influencers(
        self,
        influence_analysis: InfluenceAnalysis,
        top_n: int = 5,
        metric: str = "pagerank"
    ) -> List[InfluenceMetrics]:
        """
        Get top N influencers by a specific metric.
        
        Args:
            influence_analysis: InfluenceAnalysis object
            top_n: Number of top influencers to return
            metric: Metric to sort by ('pagerank', 'betweenness', 'in_degree', 'out_degree')
            
        Returns:
            List of InfluenceMetrics objects sorted by metric
        """
        metrics = influence_analysis.metrics
        
        if not metrics:
            return []
        
        # Sort by specified metric
        if metric == "pagerank":
            sorted_metrics = sorted(metrics, key=lambda x: x.pagerank, reverse=True)
        elif metric == "betweenness":
            sorted_metrics = sorted(metrics, key=lambda x: x.betweenness_centrality, reverse=True)
        elif metric == "in_degree":
            sorted_metrics = sorted(metrics, key=lambda x: x.in_degree, reverse=True)
        elif metric == "out_degree":
            sorted_metrics = sorted(metrics, key=lambda x: x.out_degree, reverse=True)
        elif metric == "closeness":
            sorted_metrics = sorted(metrics, key=lambda x: x.closeness_centrality, reverse=True)
        elif metric == "eigenvector":
            sorted_metrics = sorted(metrics, key=lambda x: x.eigenvector_centrality, reverse=True)
        else:
            logger.warning(f"Unknown metric: {metric}. Using pagerank instead.")
            sorted_metrics = sorted(metrics, key=lambda x: x.pagerank, reverse=True)
        
        return sorted_metrics[:top_n]
    
    def compare_speakers(
        self,
        influence_analysis: InfluenceAnalysis,
        speaker1: str,
        speaker2: str
    ) -> Dict:
        """
        Compare influence metrics between two speakers.
        
        Args:
            influence_analysis: InfluenceAnalysis object
            speaker1: First speaker label
            speaker2: Second speaker label
            
        Returns:
            Dictionary with comparison results
        """
        metrics_dict = {m.speaker: m for m in influence_analysis.metrics}
        
        if speaker1 not in metrics_dict or speaker2 not in metrics_dict:
            logger.warning(f"One or both speakers not found: {speaker1}, {speaker2}")
            return {}
        
        m1 = metrics_dict[speaker1]
        m2 = metrics_dict[speaker2]
        
        comparison = {
            "speaker1": speaker1,
            "speaker2": speaker2,
            "pagerank_diff": m1.pagerank - m2.pagerank,
            "betweenness_diff": m1.betweenness_centrality - m2.betweenness_centrality,
            "in_degree_diff": m1.in_degree - m2.in_degree,
            "out_degree_diff": m1.out_degree - m2.out_degree,
            "closeness_diff": m1.closeness_centrality - m2.closeness_centrality,
            "eigenvector_diff": m1.eigenvector_centrality - m2.eigenvector_centrality
        }
        
        return comparison
