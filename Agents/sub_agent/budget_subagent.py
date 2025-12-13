import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


# --------------------------
# Dispatcher-Called Function
# --------------------------
def generate_budget_email(recipient: str, subject: str, details_body: str):
    """
    Generates a budget email using Google Gen AI SDK.

    Args:
        recipient: Recipient email address
        subject: Subject line
        details_body: Main body describing budget/finance request
    """

    print("\n💰 Running Budget Subagent (Google Gen AI)...")

    # 1. Define System Instruction
    system_instruction = (
        "You are a Budget Subagent for GeekHaven. "
        "Your task is to generate professional, clear, and detailed budget or finance-related emails. "
        "Follow these guidelines:\n"
        "1. Address the recipient appropriately.\n"
        "2. Use a professional, concise tone.\n"
        "3. Include all details from the user's request.\n"
        "4. End politely with a closing like 'Best regards' or 'Sincerely'."
    )

    # 2. Define User Prompt
    user_prompt = (
        f"Compose a budget/finance email with the following details:\n"
        f"Recipient: {recipient}\n"
        f"Subject: {subject}\n"
        f"Details: {details_body}\n"
        "Output ONLY the final email body text."
    )

    try:
        # 3. Initialize Client
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

        # 4. Generate Content
        response = client.models.generate_content(
            model="gemini-1.5-flash-001",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,  # Lower temperature for financial precision
            ),
            contents=user_prompt
        )

        email_content = response.text

    except Exception as e:
        print(f"❌ ERROR generating budget email: {e}")
        return f"Error: {e}"

    print("\n--- [GENERATED EMAIL: BUDGET AGENT] ---")
    print(email_content)
    print("---------------------------------------\n")

    return email_content


# --------------------------
# Debug Run
# --------------------------
if __name__ == '__main__':
    generate_budget_email(
        recipient="finance@geekhaven.com",
        subject="Approval Request for Q4 Marketing Spend",
        details_body=(
            "Attached is the detailed breakdown for the Q4 marketing campaign budget, totaling $50,000. "
            "This includes line items for digital ads and influencer outreach. Approval needed by end of day Friday."
        )
    )