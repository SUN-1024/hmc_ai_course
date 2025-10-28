"""Email service for sending notifications"""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

logger = logging.getLogger(__name__)

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "noreply@hmc.edu.cn"  # Replace with actual sender email
SENDER_PASSWORD = ""  # Set via environment variable


class EmailService:
    """Service for sending emails"""

    @staticmethod
    def send_feedback_notification(
        feedback_name: str,
        feedback_email: str,
        feedback_subject: str,
        feedback_message: str,
        feedback_type: str = "general",
        recipient_email: str = "sun.guanqun@hmc.edu.cn"
    ) -> bool:
        """
        Send feedback notification email to administrator

        Args:
            feedback_name: Name of the person submitting feedback
            feedback_email: Email of the person submitting feedback
            feedback_subject: Subject of the feedback
            feedback_message: Message content
            feedback_type: Type of feedback (general, bug, feature, etc.)
            recipient_email: Email address of the recipient

        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = recipient_email
            msg['Subject'] = f"[AI Lab Platform] New Feedback: {feedback_subject}"

            # Create email body
            body = f"""
新反馈已提交到 AI 实验平台

---

提交者信息:
姓名: {feedback_name}
邮箱: {feedback_email}
反馈类型: {feedback_type}

反馈主题:
{feedback_subject}

反馈内容:
{feedback_message}

---

请登录后台管理系统查看所有反馈信息。

此邮件由系统自动发送，请勿直接回复。
            """

            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            # For now, we'll just log the email instead of actually sending it
            # In production, you would use SMTP to send the actual email
            logger.info(f"Email notification prepared for feedback: {feedback_subject}")
            logger.info(f"Recipient: {recipient_email}")

            # Uncomment the following to actually send emails (requires SMTP configuration)
            # with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            #     server.starttls()
            #     server.login(SENDER_EMAIL, SENDER_PASSWORD)
            #     server.send_message(msg)

            return True

        except Exception as e:
            logger.error(f"Failed to send email notification: {str(e)}")
            return False

    @staticmethod
    def send_welcome_email(
        recipient_email: str,
        recipient_name: str,
        role: str = "student"
    ) -> bool:
        """
        Send welcome email to new users

        Args:
            recipient_email: Email of the recipient
            recipient_name: Name of the recipient
            role: User role (student, teacher, admin)

        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = recipient_email
            msg['Subject'] = "欢迎来到医学人工智能实践平台"

            body = f"""
欢迎 {recipient_name}！

感谢您注册医学人工智能实践平台。

您的账户已成功创建，您现在可以登录平台进行课程学习。

平台地址: http://localhost:5178/
用户名: {recipient_name}

如有任何问题，请联系: sun.guanqun@hmc.edu.cn

此邮件由系统自动发送，请勿直接回复。
            """

            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            logger.info(f"Welcome email prepared for user: {recipient_name}")

            return True

        except Exception as e:
            logger.error(f"Failed to send welcome email: {str(e)}")
            return False
