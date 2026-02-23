"""Auto-generate follow-up emails with key decisions, action items, unresolved issues."""

from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EmailContent:
    """Email content structure."""
    subject: str
    body: str
    recipients: List[str]
    cc: List[str]
    attachments: List[str]


class EmailGenerator:
    """Auto-generate follow-up emails with key decisions, action items, unresolved issues."""
    
    def __init__(self):
        """Initialize email generator."""
        logger.info("EmailGenerator initialized")
    
    def generate_followup_email(
        self,
        meeting_title: str,
        meeting_date: str,
        participants: List[str],
        key_decisions: List[str],
        action_items: List[Dict],
        unresolved_issues: List[str],
        next_steps: Optional[List[str]] = None,
        summary: Optional[str] = None
    ) -> EmailContent:
        """
        Generate follow-up email.
        
        Args:
            meeting_title: Meeting title
            meeting_date: Meeting date
            participants: List of participants
            key_decisions: List of key decisions made
            action_items: List of action items
            unresolved_issues: List of unresolved issues
            next_steps: Optional next steps
            summary: Optional meeting summary
            
        Returns:
            EmailContent object
        """
        subject = f"Meeting Follow-up: {meeting_title} - {meeting_date}"
        
        # Generate email body
        body_parts = [
            f"Subject: {meeting_title}",
            f"Date: {meeting_date}",
            f"Participants: {', '.join(participants)}",
            "",
            "---",
            ""
        ]
        
        if summary:
            body_parts.extend([
                "MEETING SUMMARY",
                "=" * 50,
                summary,
                "",
            ])
        
        if key_decisions:
            body_parts.extend([
                "KEY DECISIONS",
                "=" * 50,
            ])
            for i, decision in enumerate(key_decisions, 1):
                body_parts.append(f"{i}. {decision}")
            body_parts.append("")
        
        if action_items:
            body_parts.extend([
                "ACTION ITEMS",
                "=" * 50,
            ])
            for i, action in enumerate(action_items, 1):
                assignee = action.get("assignee", "TBD")
                priority = action.get("priority", "MEDIUM")
                deadline = action.get("deadline", "TBD")
                text = action.get("text", "")
                body_parts.append(f"{i}. {text}")
                body_parts.append(f"   Assignee: {assignee} | Priority: {priority} | Deadline: {deadline}")
            body_parts.append("")
        
        if unresolved_issues:
            body_parts.extend([
                "UNRESOLVED ISSUES",
                "=" * 50,
            ])
            for i, issue in enumerate(unresolved_issues, 1):
                body_parts.append(f"{i}. {issue}")
            body_parts.append("")
        
        if next_steps:
            body_parts.extend([
                "NEXT STEPS",
                "=" * 50,
            ])
            for i, step in enumerate(next_steps, 1):
                body_parts.append(f"{i}. {step}")
            body_parts.append("")
        
        body_parts.extend([
            "---",
            "",
            "Best regards,",
            "MeetingIQ System"
        ])
        
        body = "\n".join(body_parts)
        
        email = EmailContent(
            subject=subject,
            body=body,
            recipients=participants,
            cc=[],
            attachments=[]
        )
        
        logger.info(f"Generated follow-up email for meeting: {meeting_title}")
        return email
    
    def format_as_html(self, email_content: EmailContent) -> str:
        """Format email content as HTML."""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                h1 {{ color: #333; }}
                h2 {{ color: #666; border-bottom: 2px solid #ddd; padding-bottom: 5px; }}
                ul {{ list-style-type: disc; margin-left: 20px; }}
                .action-item {{ background-color: #f9f9f9; padding: 10px; margin: 5px 0; border-left: 3px solid #007bff; }}
            </style>
        </head>
        <body>
            <h1>{email_content.subject}</h1>
            <pre style="white-space: pre-wrap;">{email_content.body}</pre>
        </body>
        </html>
        """
        return html
