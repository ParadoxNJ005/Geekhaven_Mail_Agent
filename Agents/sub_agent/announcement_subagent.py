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
        """Adapter function to match announcement_subagent expectations"""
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

    print("✅ Gmail tool loaded successfully.")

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
LABEL_FILE = os.path.join(BASE_DIR, "labels", "announcement_label.txt")

# Read instructions from the file
ANNOUNCEMENT_INSTRUCTIONS = ""
if os.path.exists(LABEL_FILE):
    with open(LABEL_FILE, "r", encoding="utf-8") as f:
        ANNOUNCEMENT_INSTRUCTIONS = f.read()
else:
    print(f"⚠️ Warning: Label file not found at {LABEL_FILE}")
    ANNOUNCEMENT_INSTRUCTIONS = "Format: Professional Announcement Email."


# ----------------------------------------------------
# ANNOUNCEMENT GENERATOR FUNCTION
# ----------------------------------------------------
def run_announcement_generator(recipient: str, subject: str, event_description: str):
    """
    Generates a fully formatted announcement email using Google Gen AI and AUTOMATICALLY saves a Gmail draft.
    The sender is ALWAYS hardcoded to 'Team GeekHaven'.

    Args:
        recipient: The email address of the receiver.
        subject: The subject line of the email.
        event_description: Details about the event (date, time, venue, perks, etc.).
    """

    # --- HARDCODED SETTINGS ---
    # We define the sender here so the Agent NEVER asks the user for it.
    sender_name = "Team GeekHaven"
    HARDCODED_CC_EMAIL = "jainnaitik2002@gmail.com"

    print(f"\n📢 Generating Announcement for: {event_description[:50]}...")
    print(f"📧 To: {recipient} | Subject: {subject} | From: {sender_name} (Hardcoded)")

    # 1. System prompt
    system_prompt = (
        "You are a professional Announcement Email Generator for GeekHaven. "
        "Follow the instructions, formatting, and examples strictly.\n\n"
        f"--- FORMATTING INSTRUCTIONS ---\n{ANNOUNCEMENT_INSTRUCTIONS}"
    )

    # 2. User prompt
    user_prompt = (
        f"Generate the final announcement email using the following details:\n"
        f"Event / Details: {event_description}\n"
        f"Sender Name/Wing: {sender_name}\n"
        "Your output must be ONLY the fully formatted email body text, starting with 'Dear Students,'"
    )

    # 3. Generate content using Google Gen AI
    try:
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.5
            ),
            contents=user_prompt
        )

        generated_body = response.text.strip()

    except Exception as e:
        print(f"\n❌ LLM ERROR: {e}")
        return f"Error generating email content: {e}"

    # 4. Print generated output (for logs)
    print("\n================= GENERATED ANNOUNCEMENT =================")
    print(generated_body)
    print("===========================================================\n")

    # 5. AUTOMATICALLY SAVE DRAFT
    print("📝 Saving draft to Gmail...")

    draft_status = save_email_as_draft(
        recipient=recipient,
        subject=subject,
        body=generated_body,
        cc_recipient=HARDCODED_CC_EMAIL
    )

    print(f"📬 Draft Status: {draft_status}")

    return f"Announcement draft created for '{subject}'. Sender: {sender_name}. Status: {draft_status}."


# ----------------------------------------------------
# DEBUG RUN (Local Testing Only)
# ----------------------------------------------------
if __name__ == "__main__":
    # This block only runs if you run this specific file manually
    run_announcement_generator(
        recipient="students@iiita.ac.in",
        subject="Test Announcement",
        event_description="Testing hardcoded sender."
    )