import httpx

from app.core.config import settings


class EmailSender:
    async def send_magic_link(self, email: str, magic_link: str) -> None:
        if not settings.resend_api_key:
            return
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                json={
                    "from": settings.auth_from_email,
                    "to": [email],
                    "subject": "Your MentorMind login link",
                    "html": (
                        "<h1>Sign in to MentorMind</h1>"
                        "<p>Use this secure link to continue your learning session:</p>"
                        f'<p><a href="{magic_link}">Open MentorMind</a></p>'
                        "<p>This link expires soon. If you did not request it, you can ignore this email.</p>"
                    ),
                    "text": f"Sign in to MentorMind: {magic_link}",
                },
            )
            response.raise_for_status()
