"""Email sender using Brevo (SendinBlue) or AWS SES."""

import os
from typing import Optional
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def send_email(user_id: str, subject: str, body: str) -> bool:
    """
    Send email notification to user.
    
    In production, integrate with:
    - Brevo (SendinBlue) API
    - AWS SES
    - SendGrid
    - Mailgun
    
    Args:
        user_id: User identifier
        subject: Email subject
        body: Email body (HTML format)
        
    Returns:
        True if email sent successfully, False otherwise
    """
    
    logger.info(f"Sending email to user {user_id}: {subject}")
    
    try:
        # Get user email from database
        user_email = _get_user_email(user_id)
        
        if not user_email:
            logger.warning(f"No email found for user {user_id}")
            return False
        
        # TODO: Replace with actual email service
        # Example with Brevo:
        # success = _send_via_brevo(user_email, subject, body)
        
        # Example with AWS SES:
        # success = _send_via_ses(user_email, subject, body)
        
        # For now, just log
        logger.info(f"Would send email to {user_email}")
        logger.debug(f"Subject: {subject}")
        logger.debug(f"Body: {body[:100]}...")
        
        return True
        
    except Exception as e:
        logger.error(f"Error sending email to {user_id}: {e}", exc_info=True)
        return False


def _get_user_email(user_id: str) -> Optional[str]:
    """Get user email from database."""
    
    # TODO: Query database
    # from src.database import get_db
    # db = get_db()
    # user = db.query(User).filter(User.id == user_id).first()
    # return user.email if user else None
    
    # Mock data
    mock_emails = {
        "user_001": "user1@example.com",
        "user_002": "user2@example.com",
        "user_003": "user3@example.com"
    }
    
    return mock_emails.get(user_id)


def _send_via_brevo(to_email: str, subject: str, body: str) -> bool:
    """
    Send email via Brevo (SendinBlue).
    
    To use:
    pip install sib-api-v3-sdk
    
    Setup:
    1. Create account at brevo.com
    2. Get API key
    3. Set BREVO_API_KEY environment variable
    """
    
    try:
        import sib_api_v3_sdk
        from sib_api_v3_sdk.rest import ApiException
        
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = os.getenv('BREVO_API_KEY')
        
        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
            sib_api_v3_sdk.ApiClient(configuration)
        )
        
        send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
            to=[{"email": to_email}],
            html_content=body,
            subject=subject,
            sender={"name": "Market Monitor", "email": os.getenv('FROM_EMAIL', 'noreply@example.com')}
        )
        
        api_response = api_instance.send_transac_email(send_smtp_email)
        logger.info(f"Email sent via Brevo: {api_response}")
        return True
        
    except ApiException as e:
        logger.error(f"Brevo API error: {e}")
        return False


def _send_via_ses(to_email: str, subject: str, body: str) -> bool:
    """
    Send email via AWS SES.
    
    To use:
    pip install boto3
    
    Setup:
    1. Configure AWS credentials
    2. Verify email addresses in SES
    3. Request production access if needed
    """
    
    try:
        import boto3
        from botocore.exceptions import ClientError
        
        client = boto3.client('ses', region_name=os.getenv('AWS_REGION', 'us-east-1'))
        
        response = client.send_email(
            Source=os.getenv('FROM_EMAIL', 'noreply@example.com'),
            Destination={'ToAddresses': [to_email]},
            Message={
                'Subject': {'Data': subject},
                'Body': {'Html': {'Data': body}}
            }
        )
        
        logger.info(f"Email sent via SES: {response['MessageId']}")
        return True
        
    except ClientError as e:
        logger.error(f"SES error: {e}")
        return False


def send_sms(user_id: str, message: str) -> bool:
    """
    Send SMS notification (for urgent alerts).
    
    Integrate with:
    - Twilio
    - AWS SNS
    - MSG91 (popular in India)
    """
    
    # TODO: Implement SMS sending
    logger.info(f"Would send SMS to user {user_id}: {message}")
    return True


def send_push_notification(user_id: str, title: str, message: str) -> bool:
    """
    Send push notification (for mobile apps).
    
    Integrate with:
    - Firebase Cloud Messaging (FCM)
    - OneSignal
    - AWS SNS
    """
    
    # TODO: Implement push notifications
    logger.info(f"Would send push to user {user_id}: {title}")
    return True
