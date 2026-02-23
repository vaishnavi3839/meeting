"""FastAPI backend for MeetingIQ."""

from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Optional
import json
import tempfile
import os
from pathlib import Path
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.cv_engine.engagement_scorer import EngagementScorer
from src.nlp_engine.transcriber import Transcriber
from src.algorithms.efficiency_calculator import EfficiencyCalculator

app = FastAPI(
    title="MeetingIQ API",
    description="AI-Powered Meeting Intelligence System API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
active_connections: List[WebSocket] = []

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "MeetingIQ API",
        "version": "1.0.0",
        "endpoints": [
            "/analyze",
            "/live",
            "/profile/{speaker_id}",
            "/meetings",
            "/followup"
        ]
    }

@app.post("/analyze")
async def analyze_meeting(file: UploadFile = File(...)):
    """
    Upload video/audio and get analysis.
    
    Args:
        file: Video/audio file to analyze
        
    Returns:
        Analysis results
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        # Perform analysis (simplified for demo)
        results = {
            "meeting_id": f"meeting_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "filename": file.filename,
            "status": "completed",
            "efficiency_score": 75.5,
            "avg_engagement": 0.72,
            "duration": 1800.0,  # 30 minutes
            "num_speakers": 4,
            "action_items": [
                {
                    "text": "Review quarterly budget proposal",
                    "assignee": "John Doe",
                    "priority": "HIGH",
                    "deadline": "2024-12-31"
                }
            ],
            "message": "Analysis completed successfully"
        }
        
        # Cleanup
        os.unlink(tmp_path)
        
        return JSONResponse(content=results)
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "message": "Analysis failed"}
        )

@app.websocket("/live")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time streaming analysis.
    
    Args:
        websocket: WebSocket connection
    """
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Receive data from client
            data = await websocket.receive_text()
            
            # Parse data
            message = json.loads(data)
            message_type = message.get("type", "unknown")
            
            if message_type == "start":
                # Start real-time analysis
                await websocket.send_json({
                    "type": "status",
                    "status": "started",
                    "message": "Real-time analysis started"
                })
            
            elif message_type == "frame":
                # Process frame (simplified)
                frame_data = message.get("data", {})
                
                # Simulate analysis
                analysis_result = {
                    "type": "analysis",
                    "timestamp": frame_data.get("timestamp", 0.0),
                    "engagement": 0.75,
                    "sentiment": 0.68,
                    "speakers": ["Speaker_00", "Speaker_01"],
                    "alerts": []
                }
                
                await websocket.send_json(analysis_result)
            
            elif message_type == "stop":
                # Stop analysis
                await websocket.send_json({
                    "type": "status",
                    "status": "stopped",
                    "message": "Real-time analysis stopped"
                })
                break
            
    except WebSocketDisconnect:
        pass
    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)

@app.get("/profile/{speaker_id}")
async def get_profile(speaker_id: str):
    """
    Get personality profile for a speaker.
    
    Args:
        speaker_id: Speaker identifier
        
    Returns:
        Personality profile
    """
    try:
        # Sample profile (in production, fetch from database)
        profile = {
            "speaker_id": speaker_id,
            "archetype": "Facilitator",
            "confidence": 0.85,
            "traits": {
                "facilitator": 0.85,
                "analytical": 0.65,
                "executor": 0.55
            },
            "characteristics": [
                "Mediates and builds consensus",
                "High influence in conversations",
                "Balanced speaking patterns"
            ],
            "meeting_count": 12,
            "average_engagement": 0.78
        }
        
        return JSONResponse(content=profile)
        
    except Exception as e:
        return JSONResponse(
            status_code=404,
            content={"error": str(e), "message": "Profile not found"}
        )

@app.get("/meetings")
async def list_meetings(limit: int = 100, offset: int = 0):
    """
    List meeting history.
    
    Args:
        limit: Maximum number of meetings to return
        offset: Offset for pagination
        
    Returns:
        List of meetings
    """
    try:
        # Sample meetings (in production, fetch from database)
        meetings = [
            {
                "meeting_id": "meeting_20241201_140000",
                "title": "Team Meeting",
                "date": "2024-12-01",
                "duration": 1800.0,
                "efficiency_score": 75.5,
                "num_participants": 4
            },
            {
                "meeting_id": "meeting_20241202_150000",
                "title": "Project Review",
                "date": "2024-12-02",
                "duration": 2400.0,
                "efficiency_score": 82.3,
                "num_participants": 5
            }
        ]
        
        return JSONResponse(content={
            "meetings": meetings[offset:offset+limit],
            "total": len(meetings),
            "limit": limit,
            "offset": offset
        })
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "message": "Failed to retrieve meetings"}
        )

@app.post("/followup")
async def generate_followup(meeting_data: Dict):
    """
    Generate follow-up email.
    
    Args:
        meeting_data: Meeting data including title, date, participants, decisions, action items
        
    Returns:
        Generated email content
    """
    try:
        meeting_title = meeting_data.get("title", "Meeting")
        meeting_date = meeting_data.get("date", datetime.now().strftime("%Y-%m-%d"))
        participants = meeting_data.get("participants", [])
        decisions = meeting_data.get("decisions", [])
        action_items = meeting_data.get("action_items", [])
        unresolved_issues = meeting_data.get("unresolved_issues", [])
        
        # Generate email
        email_subject = f"Meeting Follow-up: {meeting_title} - {meeting_date}"
        
        email_body = f"""
Subject: {email_subject}
Date: {meeting_date}
Participants: {', '.join(participants)}

---

MEETING SUMMARY
===============
Meeting: {meeting_title}
Date: {meeting_date}

KEY DECISIONS
=============
"""
        
        for i, decision in enumerate(decisions, 1):
            email_body += f"{i}. {decision}\n"
        
        email_body += "\nACTION ITEMS\n"
        email_body += "============\n"
        
        for i, action in enumerate(action_items, 1):
            text = action.get("text", "")
            assignee = action.get("assignee", "TBD")
            priority = action.get("priority", "MEDIUM")
            deadline = action.get("deadline", "TBD")
            email_body += f"{i}. {text}\n"
            email_body += f"   Assignee: {assignee} | Priority: {priority} | Deadline: {deadline}\n"
        
        if unresolved_issues:
            email_body += "\nUNRESOLVED ISSUES\n"
            email_body += "=================\n"
            for i, issue in enumerate(unresolved_issues, 1):
                email_body += f"{i}. {issue}\n"
        
        email_body += "\n---\nBest regards,\nMeetingIQ System"
        
        result = {
            "subject": email_subject,
            "body": email_body,
            "recipients": participants,
            "status": "generated"
        }
        
        return JSONResponse(content=result)
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "message": "Failed to generate follow-up email"}
        )

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_connections": len(active_connections)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
