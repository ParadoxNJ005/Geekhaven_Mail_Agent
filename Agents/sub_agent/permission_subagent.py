import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ----------------------------------------------------
# ⚠️ GMAIL TOOL INTEGRATION
# ----------------------------------------------------
try:
    # Use relative import for ADK compatibility
    from .tools.gmail_tool import GmailTool

    _gmail_tool = GmailTool()


    def save_email_as_draft(
            recipient: str,
            subject: str,
            body: str,
            cc_recipient: str = None
    ) -> str:
        """Adapter function to match permission_subagent expectations"""
        final_body = body
        if cc_recipient:
            final_body = f"{body}"

        result = _gmail_tool.create_draft(
            to=recipient,
            subject=subject,
            content=final_body
        )

        if result.get("success"):
            return "Success: Gmail draft saved."
        return f"Error: {result.get('message')}"


    print("✅ Successfully imported save_email_as_draft.")

except ImportError:
    # Mock function if tool is missing
    def save_email_as_draft(recipient: str, subject: str, body: str, cc_recipient: str = None) -> str:
        return "Error: Gmail tool not available (Check imports/credentials)."


    print("⚠️ Using MOCK save_email_as_draft. Ensure 'gmail_tool.py' is imported correctly.")

# ----------------------------------------------------
# LOAD ENV + LABEL
# ----------------------------------------------------
load_dotenv()

# Build path to the label file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LABEL_FILE = os.path.join(BASE_DIR, "labels", "permission_label.txt")

# Read instructions from the file
PERMISSION_INSTRUCTIONS = ""
if os.path.exists(LABEL_FILE):
    with open(LABEL_FILE, "r", encoding="utf-8") as f:
        PERMISSION_INSTRUCTIONS = f.read()
else:
    print(f"⚠️ Warning: Label file not found at {LABEL_FILE}")
    PERMISSION_INSTRUCTIONS = "Format: Professional Permission Request Email."


# ----------------------------------------------------
# PERMISSION GENERATOR FUNCTION
# ----------------------------------------------------
def generate_permission_email(recipient: str, subject: str, details: str, sender_name: str, sender_designation: str):
    """
    Generates a polite permission email and saves a Gmail draft.

    Args:
        recipient: The email address of the receiver (e.g. admin@iiita.ac.in).
        subject: The subject line of the email.
        details: The event details, venue required, dates, and times.
        sender_name: The name of the person sending the email (REQUIRED).
        sender_designation: The designation of the sender (e.g. "Overall Coordinator") (REQUIRED).
    """

    HARDCODED_CC_EMAIL = "jainnaitik2002@gmail.com"

    # Log to terminal (User can't see this, but helpful for debugging)
    print(f"\n📢 Generating Permission Email...")
    print(f"📧 From: {sender_name} ({sender_designation})")

    # 1. System Prompt
    system_prompt = (
        "You are a professional Permission Request Email Generator for GeekHaven. "
        "Strictly follow the format below.\n\n"
        f"{PERMISSION_INSTRUCTIONS}"
    )

    # 2. User Prompt
    user_prompt = (
        f"Recipient: {recipient}\n"
        f"Subject: {subject}\n"
        f"Event / Request Details: {details}\n"
        f"Sender Name: {sender_name}\n"
        f"Sender Designation: {sender_designation}\n\n"
        "Return ONLY the final formatted email starting with 'Respected Sir,'."
    )

    # 3. Generate Content
    try:
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.5,
            ),
            contents=user_prompt
        )

        generated_body = response.text.strip()

    except Exception as e:
        print(f"\n❌ LLM ERROR: {e}")
        return f"Error generating email content: {e}"

    # 4. Print Output
    print("\n================= GENERATED PERMISSION EMAIL =================")
    print(generated_body)
    print("==============================================================\n")

    # 5. AUTOMATICALLY SAVE DRAFT
    print("📝 Saving draft to Gmail...")

    draft_status = save_email_as_draft(
        recipient=recipient,
        subject=subject,
        body=generated_body,
        cc_recipient=HARDCODED_CC_EMAIL
    )

    print(f"🔔 Draft Status: {draft_status}")

    return f"Permission email draft created for '{subject}' sent by {sender_name}. Status: {draft_status}."


# ----------------------------------------------------
# DEBUG RUN
# ----------------------------------------------------
if __name__ == "__main__":
    # Example manual run
    generate_permission_email(
        recipient="admin@iiita.ac.in",
        subject="Test Request",
        details="Need auditorium",
        sender_name="Test User",
        sender_designation="Tester"
    )