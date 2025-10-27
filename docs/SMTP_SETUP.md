# SMTP Email Notification Setup Guide

## Overview

The AI Lab Platform supports email notifications for:
- New assignment postings
- Assignment grading completion
- System notifications
- Custom admin announcements

## Configuration

### 1. Environment Variables

Add the following to your `backend/.env` file:

```bash
# SMTP Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@yourdomain.com
SMTP_TLS=true
```

### 2. Common SMTP Providers

#### Gmail

```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # See setup instructions below
SMTP_TLS=true
```

**Gmail App Password Setup:**
1. Go to Google Account settings
2. Navigate to Security → 2-Step Verification
3. At bottom, click "App passwords"
4. Generate new app password for "Mail"
5. Use the generated 16-character password in SMTP_PASSWORD

**Important:** Regular Gmail password won't work - you MUST use an app password.

#### Outlook/Office 365

```bash
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=your-email@outlook.com
SMTP_PASSWORD=your-password
SMTP_TLS=true
```

#### SendGrid

```bash
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=your-sendgrid-api-key
SMTP_FROM=verified-sender@yourdomain.com
SMTP_TLS=true
```

**SendGrid Setup:**
1. Sign up at sendgrid.com
2. Create API key with "Mail Send" permission
3. Verify sender email address
4. Use "apikey" as username and API key as password

#### Amazon SES

```bash
SMTP_HOST=email-smtp.us-east-1.amazonaws.com
SMTP_PORT=587
SMTP_USER=your-ses-smtp-username
SMTP_PASSWORD=your-ses-smtp-password
SMTP_FROM=verified@yourdomain.com
SMTP_TLS=true
```

**SES Setup:**
1. Verify your domain or email in SES console
2. Create SMTP credentials
3. Request production access (starts in sandbox mode)

#### Custom SMTP Server

```bash
SMTP_HOST=mail.yourdomain.com
SMTP_PORT=587  # or 465 for SSL
SMTP_USER=noreply@yourdomain.com
SMTP_PASSWORD=your-password
SMTP_FROM=noreply@yourdomain.com
SMTP_TLS=true  # or false for SSL on port 465
```

### 3. Testing Email Configuration

Create a test script `test_email.py`:

```python
import os
from dotenv import load_dotenv
from app.services.email import email_service

load_dotenv()

# Test basic email
result = email_service.send_email(
    to=["test@example.com"],
    subject="Test Email from AI Lab Platform",
    body="This is a test email.",
    html_body="<p>This is a <strong>test</strong> email.</p>"
)

print(f"Email sent: {result}")

# Test assignment notification
result = email_service.send_assignment_notification(
    student_email="student@example.com",
    assignment_title="Python Basics",
    due_date="2024-02-01 23:59"
)

print(f"Assignment notification sent: {result}")
```

Run test:

```bash
cd backend
source .venv/bin/activate
python test_email.py
```

### 4. Integration with Notification System

The email service is automatically integrated with the notification system. When notifications are created, emails are sent if:

1. User has email address configured
2. SMTP is properly configured
3. User has email notifications enabled (future feature)

Example usage in code:

```python
from app.services.email import email_service

# Send assignment notification
email_service.send_assignment_notification(
    student_email=student.email,
    assignment_title=assignment.title,
    due_date=str(assignment.due_date)
)

# Send grading notification
email_service.send_grade_notification(
    student_email=student.email,
    assignment_title=assignment.title,
    score=grade.score,
    feedback=grade.feedback_md
)
```

## Email Templates

### Customizing Templates

Edit `backend/app/services/email.py` to customize email templates:

```python
def send_assignment_notification(self, student_email, assignment_title, due_date):
    subject = f"New Assignment: {assignment_title}"

    # Customize body here
    body = f"""
    Your custom plain text template
    Assignment: {assignment_title}
    Due: {due_date}
    """

    # Customize HTML here
    html_body = f"""
    <html>
        <body>
            Your custom HTML template
        </body>
    </html>
    """

    return self.send_email([student_email], subject, body, html_body)
```

### Template Variables

Available variables for templates:
- `student_email`: Student's email address
- `student_name`: Student's full name
- `assignment_title`: Assignment title
- `assignment_description`: Assignment description
- `due_date`: Assignment due date
- `score`: Grade score
- `feedback`: Grading feedback
- `course_name`: Course name
- `teacher_name`: Teacher's name

## Troubleshooting

### Common Issues

#### 1. Authentication Failed

**Symptoms:** "Username and Password not accepted" error

**Solutions:**
- Gmail: Use app password, not account password
- Check username is correct (usually full email address)
- Verify password has no extra spaces
- Enable "Less secure app access" if using older Gmail accounts

#### 2. Connection Timeout

**Symptoms:** "Connection timed out" or "Unable to connect"

**Solutions:**
- Check firewall allows outbound connections on port 587/465
- Verify SMTP host and port are correct
- Test with telnet: `telnet smtp.gmail.com 587`
- Try alternative ports (465 for SSL, 587 for TLS)

#### 3. SSL/TLS Errors

**Symptoms:** "SSL: CERTIFICATE_VERIFY_FAILED"

**Solutions:**
- Ensure SMTP_TLS is set correctly
- Update certifi: `pip install --upgrade certifi`
- Check system certificates are up to date

#### 4. Emails Going to Spam

**Solutions:**
- Verify sender domain (SPF, DKIM, DMARC records)
- Use a verified sender email address
- Avoid spam trigger words in subject/body
- Implement proper email authentication
- Consider using a dedicated email service (SendGrid, AWS SES)

#### 5. Rate Limiting

**Symptoms:** "Quota exceeded" or "Rate limit reached"

**Solutions:**
- Gmail: 500 emails/day limit for free accounts
- Use a dedicated email service for higher volumes
- Implement email queuing for bulk sends
- Batch notifications instead of individual sends

### Debug Mode

Enable debug logging to troubleshoot email issues:

```python
# In backend/app/services/email.py
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add debug statements
logger.debug(f"Connecting to {self.smtp_host}:{self.smtp_port}")
logger.debug(f"Sending email to {to}")
```

### Testing Without Real Emails

For development/testing, use a service like:

1. **Mailtrap.io** - Email testing service
   ```bash
   SMTP_HOST=smtp.mailtrap.io
   SMTP_PORT=2525
   SMTP_USER=your-mailtrap-username
   SMTP_PASSWORD=your-mailtrap-password
   ```

2. **MailHog** - Local email testing
   ```bash
   # Run MailHog with Docker
   docker run -d -p 1025:1025 -p 8025:8025 mailhog/mailhog

   # Configure
   SMTP_HOST=localhost
   SMTP_PORT=1025
   SMTP_USER=
   SMTP_PASSWORD=
   SMTP_TLS=false
   ```

## Production Best Practices

1. **Use Dedicated Email Service**
   - SendGrid, AWS SES, or Mailgun for reliability
   - Better deliverability and analytics
   - Higher sending limits

2. **Configure DNS Records**
   ```
   SPF: v=spf1 include:_spf.youremailprovider.com ~all
   DKIM: Provided by email service
   DMARC: v=DMARC1; p=quarantine; rua=mailto:admin@yourdomain.com
   ```

3. **Monitor Delivery**
   - Track bounce rates
   - Monitor spam complaints
   - Log all email attempts
   - Set up alerts for failures

4. **Email Queue**
   - Implement background job queue (Celery, RQ)
   - Retry failed sends
   - Rate limit sending
   - Batch notifications

5. **User Preferences**
   - Allow users to opt-out of notifications
   - Provide notification frequency settings
   - Offer digest emails instead of individual

6. **Security**
   - Never log passwords
   - Use environment variables for credentials
   - Rotate SMTP credentials regularly
   - Use TLS for all connections

## Future Enhancements

Planned email features:
- [ ] User email preferences dashboard
- [ ] Batch/digest email notifications
- [ ] Email templates with Jinja2
- [ ] HTML email builder
- [ ] Email delivery tracking
- [ ] Webhook for bounce/complaint handling
- [ ] Multi-language support
- [ ] Rich text editor for admin emails
- [ ] Email scheduling
- [ ] A/B testing for email content

## Support

For email setup assistance:
- Check application logs: `sudo journalctl -u ailab-backend -f`
- Test SMTP connection: Use `test_email.py` script
- Contact admin if issues persist
