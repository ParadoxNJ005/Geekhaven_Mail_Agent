import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ----------------------------------------------------
# ⚠️ GMAIL TOOL INTEGRATION
# ----------------------------------------------------
try:
    from tools.gmail_tool import GmailTool

    _gmail_tool = GmailTool()

    def save_email_as_draft(
        recipient: str,
        subject: str,
        body: str,
        cc_recipient: str = None
    ) -> str:
        """
        Wrapper to match expected interface of Gmail draft saving
        """
        final_body = body
        if cc_recipient:
            final_body = f"CC: {cc_recipient}\n\n{body}"

        result = _gmail_tool.create_draft(
            to=recipient,
            subject=subject,
            content=final_body
        )

        if result.get("success"):
            return "Success: Gmail draft saved."
        return f"Error: {result.get('message')}"

    print("✅ Gmail tool loaded successfully.")

except Exception as e:
    raise RuntimeError(
        f"❌ gmail_tool NOT loaded — cannot save drafts.\nActual error: {e}"
    )

# ----------------------------------------------------
# LOAD ENV + LABEL
# ----------------------------------------------------
load_dotenv()

LABEL_FILE = os.path.join("labels", "announcement_label.txt")

if not os.path.exists(LABEL_FILE):
    os.makedirs("labels", exist_ok=True)
    with open(LABEL_FILE, "w", encoding="utf-8") as f:
        f.write(
            "FORMAT GUIDELINES:\n"
            "1. Start with 'Respected Students,'\n"
            "2. Use formal and clear tone.\n"
            "3. End with 'Yours Faithfully,\\n[Organizer Name]\\n[Organizer Designation]'\n\n"
            "EXAMPLE:\n"
            "Respected Students,\n"
            "CC: students@iiita.ac.in\n\n"
            "Subject: Orientation Event Announcement\n\n"
            "We are excited to announce the GeekHaven Orientation on 13th Dec, 3 PM to 6 PM in the auditorium.\n\n"
            "Yours Faithfully,\n"
            "Vansh\n"
            "Overall Coordinator"
        )

with open(LABEL_FILE, "r", encoding="utf-8") as f:
    ANNOUNCEMENT_INSTRUCTIONS = f.read()


# ----------------------------------------------------
# ANNOUNCEMENT GENERATOR FUNCTION
# ----------------------------------------------------
def run_announcement_generator(recipient: str, subject: str, event_description: str, is_approved: bool = False):
    """
    Generates a fully formatted announcement email using Google Gen AI and optionally saves a Gmail draft.
    """

    sender_info = "Vansh, Overall Coordinator"
    HARDCODED_CC_EMAIL = "jainnaitik2002@gmail.com"

    print("\n📢 Running Announcement Subagent (Google Gen AI)...\n")
    print(f"🤖 Using hardcoded sender info: {sender_info}")

    # 1. System prompt
    system_prompt = (
        "You are a professional Announcement Email Generator for GeekHaven. "
        "Follow the instructions, formatting, and examples strictly.\n\n"
        f"--- FORMATTING INSTRUCTIONS ---\n{ANNOUNCEMENT_INSTRUCTIONS}"
    )

    # 2. User prompt
    user_prompt = (
        f"Generate the final announcement email using the following details:\n"
        f"Recipient: {recipient}\n"
        f"Subject: {subject}\n"
        f"Event / Details: {event_description}\n"
        f"Sender (Name + Designation): {sender_info}\n"
        "Your output must be ONLY the fully formatted email body text, starting with 'Respected Students,'"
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
        return f"Error: {e}"

    # 4. Print generated output
    print("\n================= GENERATED ANNOUNCEMENT =================")
    print(generated_body)
    print("===========================================================\n")

    # 5. Ask approval to save draft
    approval = "yes" if is_approved else input("\n📝 Approve saving as Gmail draft? (yes/no): ").strip().lower()
    if approval == "yes":
        draft_status = save_email_as_draft(
            recipient=recipient,
            subject=subject,
            body=generated_body,
            cc_recipient=HARDCODED_CC_EMAIL
        )
        print(f"\n📬 Draft Status: {draft_status}")
    else:
        print("\n❌ Draft not saved.")

    return generated_body


# ----------------------------------------------------
# DEBUG RUN
# ----------------------------------------------------
if __name__ == "__main__":
    run_announcement_generator(
        recipient="students@iiita.ac.in",
        subject="GeekHaven Orientation Announcement",
        event_description="The GeekHaven Orientation event will be held in the auditorium on 13th Dec from 3 PM to 6 PM.",
        is_approved=False
    )
