"""
Email notification service

SMTP Configuration in .env:
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@yourdomain.com
SMTP_TLS=true
"""
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Optional


class EmailService:
    """Email notification service"""

    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.smtp_from = os.getenv("SMTP_FROM", self.smtp_user)
        self.smtp_tls = os.getenv("SMTP_TLS", "true").lower() == "true"
        self.enabled = all([self.smtp_host, self.smtp_user, self.smtp_password])

    def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        html_body: Optional[str] = None,
    ) -> bool:
        """
        Send email notification

        Args:
            to: List of recipient email addresses
            subject: Email subject
            body: Plain text body
            html_body: HTML body (optional)

        Returns:
            True if successful, False otherwise
        """
        if not self.enabled:
            print(f"Email not configured. Would send to {to}: {subject}")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.smtp_from
            msg["To"] = ", ".join(to)
            msg["Subject"] = subject

            # Attach plain text
            msg.attach(MIMEText(body, "plain"))

            # Attach HTML if provided
            if html_body:
                msg.attach(MIMEText(html_body, "html"))

            # Connect and send
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                if self.smtp_tls:
                    server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            print(f"Email sent successfully to {to}")
            return True

        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    def send_assignment_notification(
        self, student_email: str, assignment_title: str, due_date: str
    ):
        """Send assignment notification to student"""
        subject = f"New Assignment: {assignment_title}"
        body = f"""
Hello,

A new assignment has been posted: {assignment_title}

Due Date: {due_date}

Please log in to the platform to view details and submit your work.

Best regards,
AI Lab Platform Team
"""
        html_body = f"""
<html>
<body>
    <p>Hello,</p>
    <p>A new assignment has been posted: <strong>{assignment_title}</strong></p>
    <p>Due Date: <strong>{due_date}</strong></p>
    <p>Please log in to the platform to view details and submit your work.</p>
    <p>Best regards,<br>AI Lab Platform Team</p>
</body>
</html>
"""
        return self.send_email([student_email], subject, body, html_body)

    def send_grade_notification(
        self, student_email: str, assignment_title: str, score: int, feedback: str
    ):
        """Send grading notification to student"""
        subject = f"Assignment Graded: {assignment_title}"
        body = f"""
Hello,

Your assignment "{assignment_title}" has been graded.

Score: {score}

Feedback:
{feedback}

Please log in to view full details.

Best regards,
AI Lab Platform Team
"""
        html_body = f"""
<html>
<body>
    <p>Hello,</p>
    <p>Your assignment <strong>"{assignment_title}"</strong> has been graded.</p>
    <p>Score: <strong>{score}</strong></p>
    <p>Feedback:</p>
    <blockquote>{feedback}</blockquote>
    <p>Please log in to view full details.</p>
    <p>Best regards,<br>AI Lab Platform Team</p>
</body>
</html>
"""
        return self.send_email([student_email], subject, body, html_body)


# Singleton instance
email_service = EmailService()
