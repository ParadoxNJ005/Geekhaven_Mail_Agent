import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ----------------------------------------------------
# ⚠️ GMAIL TOOL INTEGRATION (FIXED)
# ----------------------------------------------------
try:
    # import class, then create function alias
    from tools.gmail_tool import  GmailTool

    _gmail_tool = GmailTool()

    def save_email_as_draft(
        recipient: str,
        subject: str,
        body: str,
        cc_recipient: str = None
    ) -> str:
        """
        Adapter function to match permission_subagent expectations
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

    print("✅ Successfully imported save_email_as_draft.")

except ImportError:
    def save_email_as_draft(recipient: str, subject: str, body: str, cc_recipient: str = None) -> str:
        """Mock function if gmail_tool.py is not found."""
        print("\n--- [GMAIL DRAFT TOOL MOCK] ---")
        print(f"Draft would have been saved to: {recipient}")
        print(f"Subject: {subject}")
        if cc_recipient:
            print(f"CC: {cc_recipient}")
        print("---------------------------------")
        return "Success: Mock Draft Saved."

    print("⚠️ Using MOCK save_email_as_draft. Ensure 'gmail_tool.py' is imported correctly.")

# ----------------------------------------------------
load_dotenv()

LABEL_FILE = "labels/permission_label.txt"

if not os.path.exists(LABEL_FILE):
    os.makedirs("labels", exist_ok=True)
    with open(LABEL_FILE, "w", encoding="utf-8") as f:
        f.write(
            "FORMAT GUIDELINES:\n"
            "1. Always start with 'Respected Sir,'.\n"
            "2. Include a line for 'CC: [CC_RECIPIENT_EMAIL]'. The CC line should be the second line.\n"
            "3. Use a formal and respectful tone.\n"
            "4. End with 'Yours Faithfully,\\n[SENDER NAME]\\n[SENDER DESIGNATION]'."
        )

with open(LABEL_FILE, "r", encoding="utf-8") as f:
    PERMISSION_INSTRUCTIONS = f.read()


# ----------------------------------------------------
# Dispatcher-Called Function (UNCHANGED NAME)
# ----------------------------------------------------
def generate_permission_email(recipient: str, subject: str, details: str, is_approved: bool):
    """
    Generates the permission email using Google Gen AI and optionally saves a Gmail draft.
    """

    sender_info = "Vansh, Overall Coordinator"
    HARDCODED_CC_EMAIL = "jainnaitik2002@gmail.com"

    print("\n📢 Running Permission Subagent (Google Gen AI)...\n")

    system_prompt = (
        "You are a professional Permission Request Email Generator for GeekHaven. "
        "Strictly follow the format below.\n\n"
        f"{PERMISSION_INSTRUCTIONS}"
    )

    user_prompt = (
        f"Recipient: {recipient}\n"
        f"Subject: {subject}\n"
        f"Event / Request Details: {details}\n"
        f"Sender: {sender_info}\n\n"
        "Return ONLY the final formatted email."
    )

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
        return f"Error: {e}"

    print("\n================= GENERATED PERMISSION EMAIL =================")
    print(generated_body)
    print("==============================================================\n")

    approval = input("\n📝 Approve saving as GMail draft? (yes/no): ").strip().lower()
    if approval == 'yes':
        draft_status = save_email_as_draft(
            recipient=recipient,
            subject=subject,
            body=generated_body,
            cc_recipient=HARDCODED_CC_EMAIL
        )
        print(f"\n🔔 Draft Status: {draft_status}")
    else:
        print("\n❌ Draft not saved.")

    return generated_body


# ----------------------------------------------------
# DEBUG RUN (UNCHANGED)
# ----------------------------------------------------
if __name__ == "__main__":
    generate_permission_email(
        recipient="garnox.sembreaker@gmail.com",
        subject="Request for Auditorium Allocation",
        details="We need the auditorium on 16th Nov from 3 PM to 7 PM for GeekHaven Orientation.",
        is_approved=False
    )
