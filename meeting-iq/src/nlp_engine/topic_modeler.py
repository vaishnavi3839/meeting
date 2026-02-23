"""Topic extraction and evolution tracking using BERTopic."""

from bertopic import BERTopic
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
import numpy as np
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Topic:
    """Topic representation."""
    topic_id: int
    name: str
    keywords: List[str]
    score: float  # Topic importance score
    count: int  # Number of documents in topic


@dataclass
class TopicEvolution:
    """Topic evolution over time."""
    topic_id: int
    topic_name: str
    timeline: List[Dict]  # [{timestamp, score, count}]


class TopicModeler:
    """Use BERTopic for topic extraction and evolution tracking."""
    
    def __init__(self, language: str = "english", min_topic_size: int = 5):
        """
        Initialize topic modeler.
        
        Args:
            language: Language for topic modeling
            min_topic_size: Minimum number of documents per topic
        """
        self.language = language
        self.min_topic_size = min_topic_size
        self.model: Optional[BERTopic] = None
        logger.info(f"TopicModeler initialized with language={language}, min_topic_size={min_topic_size}")
    
    def fit_model(
        self,
        documents: List[str],
        timestamps: Optional[List[float]] = None
    ) -> BERTopic:
        """
        Fit BERTopic model on documents.
        
        Args:
            documents: List of text documents
            timestamps: Optional list of timestamps for each document
            
        Returns:
            Trained BERTopic model
        """
        if not documents:
            raise ValueError("Empty document list provided")
        
        logger.info(f"Fitting BERTopic model on {len(documents)} documents")
        
        try:
            # Initialize model
            self.model = BERTopic(
                language=self.language,
                min_topic_size=self.min_topic_size,
                calculate_probabilities=True,
                verbose=True
            )
            
            # Fit model
            topics, probabilities = self.model.fit_transform(documents)
            
            logger.info(f"Model fitted successfully. Found {len(set(topics))} topics")
            
            return self.model
            
        except Exception as e:
            logger.error(f"Topic modeling failed: {str(e)}")
            raise
    
    def extract_topics(
        self,
        documents: List[str],
        timestamps: Optional[List[float]] = None
    ) -> List[Topic]:
        """
        Extract topics from documents.
        
        Args:
            documents: List of text documents
            timestamps: Optional list of timestamps for each document
            
        Returns:
            List of Topic objects
        """
        if self.model is None:
            self.fit_model(documents, timestamps)
        
        if self.model is None:
            raise RuntimeError("Failed to fit topic model")
        
        try:
            # Get topic information
            topic_info = self.model.get_topic_info()
            topics = []
            
            for idx, row in topic_info.iterrows():
                topic_id = int(row['Topic'])
                count = int(row['Count'])
                
                # Skip outliers topic (-1)
                if topic_id == -1:
                    continue
                
                # Get keywords for topic
                topic_words = self.model.get_topic(topic_id)
                keywords = [word for word, score in topic_words[:10]]  # Top 10 keywords
                
                # Get topic name (most representative keyword)
                name = keywords[0] if keywords else f"Topic {topic_id}"
                
                # Calculate importance score (normalized count)
                total_docs = len(documents)
                score = count / total_docs if total_docs > 0 else 0.0
                
                topic = Topic(
                    topic_id=topic_id,
                    name=name,
                    keywords=keywords,
                    score=score,
                    count=count
                )
                topics.append(topic)
            
            # Sort by score (most important first)
            topics.sort(key=lambda x: x.score, reverse=True)
            
            logger.info(f"Extracted {len(topics)} topics")
            return topics
            
        except Exception as e:
            logger.error(f"Topic extraction failed: {str(e)}")
            return []
    
    def track_topic_evolution(
        self,
        documents: List[str],
        timestamps: List[float],
        time_window: float = 300.0  # 5 minutes
    ) -> List[TopicEvolution]:
        """
        Track topic evolution over time.
        
        Args:
            documents: List of text documents
            timestamps: List of timestamps for each document
            time_window: Time window for grouping documents (seconds)
            
        Returns:
            List of TopicEvolution objects
        """
        if len(documents) != len(timestamps):
            raise ValueError("Documents and timestamps must have same length")
        
        if self.model is None:
            self.fit_model(documents, timestamps)
        
        # Group documents by time windows
        time_windows = {}
        for i, (doc, ts) in enumerate(zip(documents, timestamps)):
            window_id = int(ts // time_window)
            if window_id not in time_windows:
                time_windows[window_id] = []
            time_windows[window_id].append((i, doc, ts))
        
        # Extract topics for each time window
        all_topics = set()
        window_topics = {}
        
        for window_id, window_docs in time_windows.items():
            window_texts = [doc for _, doc, _ in window_docs]
            window_ts = [ts for _, _, ts in window_docs]
            
            # Fit model on this window
            window_model = BERTopic(language=self.language, min_topic_size=2, verbose=False)
            window_topics_list, _ = window_model.fit_transform(window_texts)
            
            # Get unique topics
            unique_topics = set(window_topics_list)
            all_topics.update(unique_topics)
            
            # Store topic counts
            topic_counts = {}
            for topic_id in unique_topics:
                if topic_id != -1:  # Skip outliers
                    topic_counts[topic_id] = window_topics_list.count(topic_id)
            
            window_topics[window_id] = {
                "topics": topic_counts,
                "timestamp": min(window_ts) if window_ts else window_id * time_window,
                "model": window_model
            }
        
        # Build evolution timeline for each topic
        topic_evolutions = []
        
        # Get topic names from main model
        if self.model is None:
            return []
        
        topic_names = {}
        for topic_id in all_topics:
            if topic_id != -1:
                try:
                    topic_words = self.model.get_topic(topic_id)
                    topic_names[topic_id] = topic_words[0][0] if topic_words else f"Topic {topic_id}"
                except:
                    topic_names[topic_id] = f"Topic {topic_id}"
        
        for topic_id in sorted(all_topics):
            if topic_id == -1:  # Skip outliers
                continue
            
            timeline = []
            for window_id in sorted(window_topics.keys()):
                window_data = window_topics[window_id]
                topics = window_data["topics"]
                timestamp = window_data["timestamp"]
                
                count = topics.get(topic_id, 0)
                total = sum(topics.values())
                score = count / total if total > 0 else 0.0
                
                timeline.append({
                    "timestamp": timestamp,
                    "score": score,
                    "count": count
                })
            
            evolution = TopicEvolution(
                topic_id=topic_id,
                topic_name=topic_names.get(topic_id, f"Topic {topic_id}"),
                timeline=timeline
            )
            topic_evolutions.append(evolution)
        
        logger.info(f"Tracked evolution of {len(topic_evolutions)} topics over {len(time_windows)} time windows")
        return topic_evolutions
    
    def assign_topics(
        self,
        documents: List[str]
    ) -> Tuple[List[int], List[float]]:
        """
        Assign topics to documents.
        
        Args:
            documents: List of text documents
            
        Returns:
            Tuple of (topic_ids, probabilities)
        """
        if self.model is None:
            raise RuntimeError("Model not fitted. Call fit_model() or extract_topics() first")
        
        try:
            topics, probabilities = self.model.transform(documents)
            return topics, probabilities.tolist() if hasattr(probabilities, 'tolist') else probabilities
            
        except Exception as e:
            logger.error(f"Topic assignment failed: {str(e)}")
            return [], []
    
    def get_topic_keywords(self, topic_id: int, top_n: int = 10) -> List[Tuple[str, float]]:
        """
        Get keywords for a specific topic.
        
        Args:
            topic_id: Topic identifier
            top_n: Number of top keywords to return
            
        Returns:
            List of (keyword, score) tuples
        """
        if self.model is None:
            raise RuntimeError("Model not fitted")
        
        try:
            topic_words = self.model.get_topic(topic_id)
            return topic_words[:top_n] if topic_words else []
            
        except Exception as e:
            logger.warning(f"Failed to get keywords for topic {topic_id}: {str(e)}")
            return []
    
    def visualize_topics(self, save_path: Optional[str] = None):
        """
        Visualize topics (returns HTML or saves to file).
        
        Args:
            save_path: Optional path to save visualization
            
        Returns:
            Visualization HTML or None if saved to file
        """
        if self.model is None:
            raise RuntimeError("Model not fitted")
        
        try:
            fig = self.model.visualize_topics()
            
            if save_path:
                fig.write_html(save_path)
                logger.info(f"Topic visualization saved to {save_path}")
                return None
            else:
                return fig
                
        except Exception as e:
            logger.error(f"Topic visualization failed: {str(e)}")
            return None
