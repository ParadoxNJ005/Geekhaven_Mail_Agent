import base64
import json
import os
from email.message import EmailMessage
from typing import Dict, Any, Optional

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.exceptions import RefreshError

# -------------------------------------------------
# ENV SETUP
# -------------------------------------------------
load_dotenv()

CREDENTIALS_FILE = os.getenv("CREDENTIALS", "credentials.json")
TOKEN_FILE = os.getenv("TOKEN", "token.json")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CREDENTIALS_PATH = os.path.join(BASE_DIR, CREDENTIALS_FILE)
TOKEN_PATH = os.path.join(BASE_DIR, TOKEN_FILE)


# -------------------------------------------------
# GMAIL TOOL (DRAFT VERSION)
# -------------------------------------------------
class GmailTool:
    """Standalone Gmail Draft Tool"""

    SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]

    def __init__(self):
        self._credentials = None
        self._load_credentials()

    # ------------------ INTERNAL HELPERS ------------------

    def _load_credentials(self) -> None:
        try:
            if os.path.exists(TOKEN_PATH):
                self._credentials = Credentials.from_authorized_user_file(
                    TOKEN_PATH, self.SCOPES
                )
        except (FileNotFoundError, json.JSONDecodeError):
            self._credentials = None

    def _save_credentials(self, credentials: Credentials) -> None:
        with open(TOKEN_PATH, "w") as token:
            token.write(credentials.to_json())

    def _ensure_valid_credentials(self) -> bool:
        if not self._credentials:
            return False

        if self._credentials.expired and self._credentials.refresh_token:
            try:
                self._credentials.refresh(Request())
                self._save_credentials(self._credentials)
                return True
            except RefreshError:
                return False

        return not self._credentials.expired

    # ------------------ AUTH ------------------

    def authenticate(self) -> Dict[str, Any]:
        if not os.path.exists(CREDENTIALS_PATH):
            return {
                "success": False,
                "message": f"❌ credentials.json not found at {CREDENTIALS_PATH}"
            }

        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_PATH, self.SCOPES
            )
            credentials = flow.run_local_server(port=0)

            self._credentials = credentials
            self._save_credentials(credentials)

            return {
                "success": True,
                "message": "✅ Successfully authenticated with Gmail"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Authentication failed: {str(e)}"
            }

    def get_auth_status(self) -> Dict[str, Any]:
        if not self._credentials:
            return {
                "authenticated": False,
                "valid": False,
                "message": "No credentials found. Please authenticate."
            }

        is_valid = self._ensure_valid_credentials()

        return {
            "authenticated": True,
            "valid": is_valid,
            "expired": self._credentials.expired,
            "has_refresh_token": bool(self._credentials.refresh_token),
            "message": "Ready to create drafts" if is_valid else "Authentication required"
        }

    # ------------------ DRAFT CREATION ------------------

    def create_draft(
        self,
        to: str,
        subject: str,
        content: str,
        from_email: Optional[str] = None
    ) -> Dict[str, Any]:

        if not to or not subject or not content:
            return {
                "success": False,
                "message": "Missing required fields: to, subject, content"
            }

        if not self._ensure_valid_credentials():
            return {
                "success": False,
                "message": "Authentication required. Please authenticate first."
            }

        try:
            service = build("gmail", "v1", credentials=self._credentials)

            # Create email
            message = EmailMessage()
            message.set_content(content)
            message["To"] = to
            message["Subject"] = subject
            if from_email:
                message["From"] = from_email

            # Encode message
            encoded_message = base64.urlsafe_b64encode(
                message.as_bytes()
            ).decode()

            draft = service.users().drafts().create(
                userId="me",
                body={
                    "message": {
                        "raw": encoded_message
                    }
                }
            ).execute()

            return {
                "success": True,
                "draft_id": draft.get("id"),
                "message": "✅ Draft saved successfully"
            }

        except HttpError as e:
            return {
                "success": False,
                "message": f"Gmail API error: {e}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Unexpected error: {e}"
            }


# -------------------------------------------------
# TEST RUNNER
# -------------------------------------------------
if __name__ == "__main__":
    print("🚀 Running Gmail Draft Tool Test\n")

    gmail = GmailTool()

    print("🔍 Auth status BEFORE authentication:")
    print(gmail.get_auth_status())

    print("\n🔐 Starting authentication flow...")
    auth_result = gmail.authenticate()
    print(auth_result)

    print("\n🔍 Auth status AFTER authentication:")
    print(gmail.get_auth_status())

    print("\n📝 Creating email draft...")
    result = gmail.create_draft(
        to="your_email@gmail.com",  # 🔴 CHANGE THIS
        subject="Gmail Draft Test",
        content="This email was saved as a draft using Gmail API."
    )

    print("\n✅ Final Result:")
    print(result)
