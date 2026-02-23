"""Use DBSCAN and K-means for pattern detection."""

import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Cluster:
    """Cluster representation."""
    cluster_id: int
    center: np.ndarray
    size: int
    members: List[int]  # Indices of cluster members
    label: Optional[str] = None


class PatternClusterer:
    """Use DBSCAN and K-means for pattern detection."""
    
    def __init__(self):
        """Initialize pattern clusterer."""
        logger.info("PatternClusterer initialized")
    
    def cluster_with_dbscan(
        self,
        data: np.ndarray,
        eps: float = 0.5,
        min_samples: int = 5
    ) -> List[Cluster]:
        """
        Cluster data using DBSCAN.
        
        Args:
            data: Input data array (n_samples, n_features)
            eps: Maximum distance between samples in same neighborhood
            min_samples: Minimum number of samples in neighborhood
            
        Returns:
            List of Cluster objects
        """
        if data.size == 0:
            logger.warning("Empty data provided for clustering")
            return []
        
        logger.info(f"Clustering {len(data)} samples with DBSCAN (eps={eps}, min_samples={min_samples})")
        
        try:
            # Fit DBSCAN
            dbscan = DBSCAN(eps=eps, min_samples=min_samples)
            labels = dbscan.fit_predict(data)
            
            # Extract clusters (excluding noise points labeled as -1)
            unique_labels = set(labels)
            unique_labels.discard(-1)  # Remove noise label
            
            clusters = []
            for cluster_id in unique_labels:
                members = np.where(labels == cluster_id)[0].tolist()
                cluster_data = data[members]
                center = np.mean(cluster_data, axis=0)
                
                cluster = Cluster(
                    cluster_id=int(cluster_id),
                    center=center,
                    size=len(members),
                    members=members
                )
                clusters.append(cluster)
            
            # Count noise points
            noise_count = np.sum(labels == -1)
            if noise_count > 0:
                logger.info(f"Found {len(clusters)} clusters and {noise_count} noise points")
            else:
                logger.info(f"Found {len(clusters)} clusters")
            
            return clusters
            
        except Exception as e:
            logger.error(f"DBSCAN clustering failed: {str(e)}")
            return []
    
    def cluster_with_kmeans(
        self,
        data: np.ndarray,
        n_clusters: int = 3,
        random_state: int = 42
    ) -> List[Cluster]:
        """
        Cluster data using K-means.
        
        Args:
            data: Input data array (n_samples, n_features)
            n_clusters: Number of clusters to form
            random_state: Random state for reproducibility
            
        Returns:
            List of Cluster objects
        """
        if data.size == 0:
            logger.warning("Empty data provided for clustering")
            return []
        
        n_clusters = min(n_clusters, len(data))  # Can't have more clusters than samples
        
        logger.info(f"Clustering {len(data)} samples with K-means (n_clusters={n_clusters})")
        
        try:
            # Fit K-means
            kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
            labels = kmeans.fit_predict(data)
            centers = kmeans.cluster_centers_
            
            # Extract clusters
            clusters = []
            for cluster_id in range(n_clusters):
                members = np.where(labels == cluster_id)[0].tolist()
                
                if len(members) > 0:  # Only include non-empty clusters
                    cluster = Cluster(
                        cluster_id=int(cluster_id),
                        center=centers[cluster_id],
                        size=len(members),
                        members=members
                    )
                    clusters.append(cluster)
            
            logger.info(f"Found {len(clusters)} clusters")
            return clusters
            
        except Exception as e:
            logger.error(f"K-means clustering failed: {str(e)}")
            return []
    
    def cluster_engagement_patterns(
        self,
        engagement_scores: List[float],
        timestamps: List[float],
        method: str = "dbscan"
    ) -> List[Cluster]:
        """
        Cluster engagement patterns over time.
        
        Args:
            engagement_scores: List of engagement scores
            timestamps: List of timestamps
            method: Clustering method ('dbscan' or 'kmeans')
            
        Returns:
            List of Cluster objects
        """
        if len(engagement_scores) != len(timestamps):
            raise ValueError("Engagement scores and timestamps must have same length")
        
        if len(engagement_scores) < 2:
            logger.warning("Not enough data for clustering")
            return []
        
        # Prepare features: [engagement_score, normalized_timestamp]
        normalized_timestamps = np.array(timestamps)
        if normalized_timestamps.max() > normalized_timestamps.min():
            normalized_timestamps = (normalized_timestamps - normalized_timestamps.min()) / \
                                   (normalized_timestamps.max() - normalized_timestamps.min())
        
        features = np.column_stack([
            np.array(engagement_scores),
            normalized_timestamps
        ])
        
        if method.lower() == "dbscan":
            return self.cluster_with_dbscan(features, eps=0.2, min_samples=3)
        elif method.lower() == "kmeans":
            n_clusters = min(3, len(features))
            return self.cluster_with_kmeans(features, n_clusters=n_clusters)
        else:
            raise ValueError(f"Unknown clustering method: {method}")
    
    def identify_patterns(
        self,
        clusters: List[Cluster],
        engagement_scores: List[float],
        timestamps: List[float]
    ) -> Dict[str, List[Dict]]:
        """
        Identify patterns from clusters.
        
        Args:
            clusters: List of Cluster objects
            engagement_scores: Original engagement scores
            timestamps: Original timestamps
            
        Returns:
            Dictionary with pattern labels and segments
        """
        if not clusters:
            return {}
        
        patterns = {
            "high_engagement": [],
            "low_engagement": [],
            "variable_engagement": []
        }
        
        for cluster in clusters:
            cluster_scores = [engagement_scores[i] for i in cluster.members]
            cluster_times = [timestamps[i] for i in cluster.members]
            
            avg_score = np.mean(cluster_scores)
            
            pattern_info = {
                "cluster_id": cluster.cluster_id,
                "start_time": min(cluster_times),
                "end_time": max(cluster_times),
                "duration": max(cluster_times) - min(cluster_times),
                "avg_engagement": avg_score,
                "size": cluster.size
            }
            
            if avg_score >= 0.7:
                patterns["high_engagement"].append(pattern_info)
            elif avg_score <= 0.3:
                patterns["low_engagement"].append(pattern_info)
            else:
                patterns["variable_engagement"].append(pattern_info)
        
        logger.info(f"Identified patterns: "
                   f"High engagement: {len(patterns['high_engagement'])}, "
                   f"Low engagement: {len(patterns['low_engagement'])}, "
                   f"Variable: {len(patterns['variable_engagement'])}")
        
        return patterns
