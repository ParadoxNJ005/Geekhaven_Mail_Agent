import os
from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent

# Load environment variables
load_dotenv()

# Path to the label file
LABEL_PATH = os.path.join("labels", "announcement_label.txt")

def load_announcement_label():
    """Load the announcement template + examples from the text file."""
    with open(LABEL_PATH, "r", encoding="utf-8") as f:
        return f.read()

# Load label content once
ANNOUNCEMENT_LABEL = load_announcement_label()


def run_announcement_generator(event_description: str, model="gemini-2.5-flash"):
    """
    Generates a fully formatted announcement email using Google ADK.
    Returns the email body as a string.
    """

    # System prompt / backstory
    system_prompt = (
        "You are the Announcement Subagent of the GeekHaven Mail System. "
        "You generate fully formatted announcement emails following strict templates.\n\n"
        "Below are the INSTRUCTIONS + TEMPLATE + 3 EXAMPLES. "
        "Follow them EXACTLY:\n\n"
        f"{ANNOUNCEMENT_LABEL}"
    )

    # Create ADK Agent
    agent = Agent(
        name="announcement_subagent",
        model=model,
        description="Generates GeekHaven announcement emails",
        instruction=system_prompt,
        # verbose=True
    )

    # Run the agent with the user-provided event description
    result = agent.run(event_description)

    return result
