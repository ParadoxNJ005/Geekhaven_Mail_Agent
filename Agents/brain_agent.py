# agents/brain_agent.py

from google import genai
from google.genai import types
import os
import time

# --- File Paths ---
GEEKHAVEN_INFO_PATH = "labels/geek_info.txt"
BRAIN_BACKSTORY_PATH = "labels/brain_backstory.txt"


# --- File Loader ---
def load_file(path, fallback):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return fallback


# CHANGE 1: Update default model to gemini-1.5-flash
def load_brain_agent(llm_model="gemini-2.5-flash"):
    """
    Configures the System Instruction (Backstory) and Prompt Template (Task).
    """
    geekhaven_info = load_file(GEEKHAVEN_INFO_PATH, "Geekhaven information not found.")
    brain_base = load_file(BRAIN_BACKSTORY_PATH, "Backstory not found.")

    role = "Role: Brain Onboarding Agent - Intent Classifier"
    goal = "Goal: Analyze the user request and classify the intent with reasoning."

    final_backstory = (
            f"{role}\n{goal}\n\n" +
            brain_base +
            "\n\n--- GEEKHAVEN INFO ---\n" +
            geekhaven_info +
            "\n-----------------------"
    )

    task_prompt_template = (
        "Analyze the following user request using the Geekhaven info from the system instruction. "
        "Then output the final classification (Announcement, Permission, Budget, Sponsorship, or General Query) "
        "with a short explanation.\n\n"
        "USER REQUEST: {user_request}\n\n"
        "EXPECTED OUTPUT FORMAT:\n"
        "INTENT: <category>\n"
        "REASON: <short explanation>"
    )

    return {
        "model": llm_model,
        "system_instruction": final_backstory,
        "prompt_template": task_prompt_template
    }


def classify_intent(user_request: str, llm_model="gemini-2.5-flash"):
    """Public function used by main.py with basic retry logic"""

    agent_config = load_brain_agent(llm_model)
    client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
    formatted_prompt = agent_config["prompt_template"].format(user_request=user_request)

    # CHANGE 2: Simple Retry Logic for 429 Errors
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=agent_config["model"],
                config=types.GenerateContentConfig(
                    system_instruction=agent_config["system_instruction"],
                    temperature=0.1,
                ),
                contents=formatted_prompt
            )
            return response.text

        except Exception as e:
            # Check if it's a quota error (429)
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                wait_time = (attempt + 1) * 5  # Wait 5s, then 10s...
                print(f"⚠️ Quota exceeded. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                # If it's a different error, crash immediately
                raise e

    return "INTENT: Unknown\nREASON: API Quota Exceeded after retries."