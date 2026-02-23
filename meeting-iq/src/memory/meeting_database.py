"""SQLite database for meetings, action items, commitments."""

import sqlite3
import json
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MeetingRecord:
    """Meeting database record."""
    meeting_id: str
    title: str
    date: str
    duration: float
    participants: List[str]
    efficiency_score: float
    engagement_score: float
    action_items: List[Dict]
    summary: str
    metadata: Dict


class MeetingDatabase:
    """SQLite database for meetings, action items, commitments."""
    
    def __init__(self, db_path: str = "data/meetings.db"):
        """
        Initialize meeting database.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.conn = None
        self._init_database()
        logger.info(f"MeetingDatabase initialized: {db_path}")
    
    def _init_database(self):
        """Initialize database schema."""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        
        cursor = self.conn.cursor()
        
        # Meetings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meetings (
                meeting_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                date TEXT NOT NULL,
                duration REAL,
                participants TEXT,
                efficiency_score REAL,
                engagement_score REAL,
                action_items TEXT,
                summary TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Action items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS action_items (
                action_id INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_id TEXT,
                text TEXT NOT NULL,
                assignee TEXT,
                deadline TEXT,
                priority TEXT,
                status TEXT DEFAULT 'pending',
                completed_at TEXT,
                FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id)
            )
        """)
        
        # Commitments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS commitments (
                commitment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_id TEXT,
                speaker TEXT,
                text TEXT NOT NULL,
                context TEXT,
                status TEXT DEFAULT 'pending',
                verified_at TEXT,
                FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id)
            )
        """)
        
        self.conn.commit()
        logger.info("Database schema initialized")
    
    def save_meeting(self, meeting_record: MeetingRecord) -> bool:
        """Save meeting record to database."""
        cursor = self.conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO meetings 
                (meeting_id, title, date, duration, participants, efficiency_score, 
                 engagement_score, action_items, summary, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                meeting_record.meeting_id,
                meeting_record.title,
                meeting_record.date,
                meeting_record.duration,
                json.dumps(meeting_record.participants),
                meeting_record.efficiency_score,
                meeting_record.engagement_score,
                json.dumps(meeting_record.action_items),
                meeting_record.summary,
                json.dumps(meeting_record.metadata)
            ))
            
            self.conn.commit()
            logger.info(f"Meeting saved: {meeting_record.meeting_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save meeting: {str(e)}")
            self.conn.rollback()
            return False
    
    def get_meeting(self, meeting_id: str) -> Optional[Dict]:
        """Get meeting record by ID."""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT * FROM meetings WHERE meeting_id = ?", (meeting_id,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_all_meetings(self, limit: int = 100) -> List[Dict]:
        """Get all meetings."""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT * FROM meetings ORDER BY date DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def save_action_items(self, meeting_id: str, action_items: List[Dict]) -> bool:
        """Save action items for a meeting."""
        cursor = self.conn.cursor()
        
        try:
            for action in action_items:
                cursor.execute("""
                    INSERT INTO action_items 
                    (meeting_id, text, assignee, deadline, priority, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    meeting_id,
                    action.get("text", ""),
                    action.get("assignee"),
                    action.get("deadline"),
                    action.get("priority", "MEDIUM"),
                    action.get("status", "pending")
                ))
            
            self.conn.commit()
            logger.info(f"Saved {len(action_items)} action items for meeting {meeting_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save action items: {str(e)}")
            self.conn.rollback()
            return False
    
    def get_action_items(self, meeting_id: Optional[str] = None, status: Optional[str] = None) -> List[Dict]:
        """Get action items (optionally filtered by meeting_id or status)."""
        cursor = self.conn.cursor()
        
        if meeting_id and status:
            cursor.execute("SELECT * FROM action_items WHERE meeting_id = ? AND status = ?", (meeting_id, status))
        elif meeting_id:
            cursor.execute("SELECT * FROM action_items WHERE meeting_id = ?", (meeting_id,))
        elif status:
            cursor.execute("SELECT * FROM action_items WHERE status = ?", (status,))
        else:
            cursor.execute("SELECT * FROM action_items")
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
