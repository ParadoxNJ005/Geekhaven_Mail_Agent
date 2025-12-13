import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# --------------------------
# Load environment variables
# --------------------------
load_dotenv()

# Path to general label instructions
# Adjusted to work if running from project root
LABEL_FILE = os.path.join("labels", "general.txt")


# --------------------------
# Load template instructions
# --------------------------
def load_instructions():
    if os.path.exists(LABEL_FILE):
        with open(LABEL_FILE, "r", encoding="utf-8") as f:
            return f.read()
    else:
        # Create default if missing
        os.makedirs("labels", exist_ok=True)
        default_text = "Instruction: Provide a clear, helpful, and concise response to the user's query."
        with open(LABEL_FILE, "w", encoding="utf-8") as f:
            f.write(default_text)
        return default_text


TEMPLATE_INSTRUCTION = load_instructions()


# --------------------------
# Dispatcher-Called Function
# --------------------------
class GeneralLabel:
    """Wraps the LLM-generated general query result."""

    def __init__(self, query_result: str):
        self.query_result = query_result

    def __str__(self):
        return f"{self.query_result}"


def generate_general_query_email(recipient: str, subject: str, query_response: str):
    """
    Generates a general query response using Google Gen AI SDK.
    Prints a formatted block instead of an email.
    """

    print("\nℹ️ Running General Query Subagent (Google Gen AI)...")

    # 1. Define System Instruction
    system_instruction = (
        "You are GeekHaven's General Query Response Agent. "
        "Your task is to respond clearly and concisely to any general queries from users. "
        "Follow these instructions:\n"
        f"{TEMPLATE_INSTRUCTION}\n"
        "Do NOT generate an email. Output only the clean response text."
    )

    # 2. Define User Prompt
    final_prompt = (
        f"User Query:\n\"{query_response}\"\n\n"
        "Respond clearly and concisely following instructions. Do not generate an email."
    )

    try:
        # 3. Initialize Client
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

        # 4. Generate Content
        # Using stable model 'gemini-1.5-flash-001'
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.5,
            ),
            contents=final_prompt
        )

        llm_response = response.text

    except Exception as e:
        print(f"❌ ERROR generating general query response: {e}")
        llm_response = f"Error: {e}"

    # 5. Wrap and Print Result
    wrapped = GeneralLabel(llm_response)

    print(f"""

--- [GENERAL QUERY RESULT] -------------------------
Recipient: {recipient}
Subject: {subject}

{wrapped}

---------------------------------------------------

""")
    return wrapped


# --------------------------
# Debug Run
# --------------------------
if __name__ == "__main__":
    generate_general_query_email(
        recipient="student@iiita.ac.in",
        subject="Timings for CP class",
        query_response="What are the timings for the competitive programming class tomorrow?"
    )