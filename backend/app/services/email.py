import asyncio
import logging
import httpx
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    @staticmethod
    async def send_email(to_email: str, subject: str, body: str) -> bool:
        """
        Send an email using Mailgun API via httpx.
        """
        if not settings.MAILGUN_API_KEY:
            logger.warning("MAILGUN_API_KEY not configured. Simulating email sending.")
            await asyncio.sleep(1)
            logger.info(f"✅ [MOCK] EMAIL SENT | To: {to_email} | Subject: {subject}")
            return True

        logger.info(f"Preparing to send email to: {to_email} via Mailgun")
        
        url = "https://api.mailgun.net/v3/techproductdev.com/messages"
        
        # Mailgun uses Basic Auth
        auth = ("api", settings.MAILGUN_API_KEY)
        
        # Mailgun expects form data, not JSON
        data = {
            "from": "Alma Lead Management <postmaster@techproductdev.com>",
            "to": [to_email],
            "subject": subject,
            "text": body
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, auth=auth, data=data, timeout=10.0)
                
            if response.status_code in (200, 201, 202):
                logger.info(f"✅ EMAIL SENT | To: {to_email} | Subject: {subject}")
                return True
            else:
                logger.error(f"❌ MAILGUN ERROR {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ FAILED TO SEND EMAIL to {to_email}: {str(e)}")
            return False
