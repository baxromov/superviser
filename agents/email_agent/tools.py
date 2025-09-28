"""Email agent tools using LangChain tool decorator."""

import logging
from typing import List, Dict, Any
from langchain_core.tools import tool
from config import EMAIL_HOST, EMAIL_PORT, EMAIL_USERNAME, EMAIL_PASSWORD

logger = logging.getLogger(__name__)


@tool
def send_email(to: str, subject: str, body: str, attachments: List[str] = None) -> str:
    """
    Send an email to specified recipients.

    Args:
        to: Email address of the recipient
        subject: Email subject line
        body: Email body content
        attachments: Optional list of file paths to attach

    Returns:
        Success message or error description
    """
    try:
        # Dummy implementation - replace with actual email sending logic
        logger.info(f"📧 Sending email to {to}")
        logger.info(f"Subject: {subject}")
        logger.info(f"Body: {body[:100]}...")

        if attachments:
            logger.info(f"Attachments: {attachments}")

        # Simulate email sending
        return f"✅ Email sent successfully to {to} with subject '{subject}'"

    except Exception as e:
        error_msg = f"❌ Failed to send email: {str(e)}"
        logger.error(error_msg)
        return error_msg


@tool
def read_emails(folder: str = "INBOX", limit: int = 10) -> List[Dict[str, Any]]:
    """
    Read emails from a specified folder.

    Args:
        folder: Email folder to read from (default: INBOX)
        limit: Maximum number of emails to retrieve

    Returns:
        List of email dictionaries with id, from, subject, date, and preview
    """
    try:
        logger.info(f"📬 Reading {limit} emails from {folder}")

        # Dummy implementation - replace with actual email reading logic
        dummy_emails = [
            {
                "id": f"email_{i}",
                "from": f"sender{i}@example.com",
                "subject": f"Sample Email {i}",
                "date": "2024-01-01T10:00:00Z",
                "preview": f"This is a preview of email {i}..."
            }
            for i in range(1, min(limit + 1, 6))  # Return up to 5 dummy emails
        ]

        logger.info(f"📨 Retrieved {len(dummy_emails)} emails")
        return dummy_emails

    except Exception as e:
        error_msg = f"❌ Failed to read emails: {str(e)}"
        logger.error(error_msg)
        return []


@tool
def search_emails(query: str, folder: str = "INBOX", limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search for emails matching a query.

    Args:
        query: Search query string
        folder: Email folder to search in
        limit: Maximum number of results

    Returns:
        List of matching email dictionaries
    """
    try:
        logger.info(f"🔍 Searching emails for: {query}")

        # Dummy implementation - replace with actual search logic
        dummy_results = [
            {
                "id": "search_result_1",
                "from": "important@example.com",
                "subject": f"Email containing '{query}'",
                "date": "2024-01-01T10:00:00Z",
                "preview": f"This email matches your search for '{query}'..."
            }
        ]

        logger.info(f"🎯 Found {len(dummy_results)} matching emails")
        return dummy_results

    except Exception as e:
        error_msg = f"❌ Failed to search emails: {str(e)}"
        logger.error(error_msg)
        return []


@tool
def get_email_content(email_id: str) -> Dict[str, Any]:
    """
    Get the full content of a specific email.

    Args:
        email_id: ID of the email to retrieve

    Returns:
        Dictionary with full email content
    """
    try:
        logger.info(f"📖 Getting content for email: {email_id}")

        # Dummy implementation - replace with actual email retrieval logic
        dummy_content = {
            "id": email_id,
            "from": "sender@example.com",
            "to": EMAIL_USERNAME or "user@example.com",
            "subject": "Sample Email Content",
            "date": "2024-01-01T10:00:00Z",
            "body_text": "This is the full text content of the email.",
            "body_html": "<p>This is the full HTML content of the email.</p>",
            "attachments": []
        }

        logger.info(f"📄 Retrieved email content: {email_id}")
        return dummy_content

    except Exception as e:
        error_msg = f"❌ Failed to get email content: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}