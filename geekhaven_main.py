import os
import re
from dotenv import load_dotenv

# --- 1. Import Subagents ---
from Agents.sub_agent.announcement_subagent import run_announcement_generator
from Agents.sub_agent.budget_subagent import generate_budget_email
from Agents.sub_agent.sponsor_subagent import generate_sponsor_email
from Agents.sub_agent.general_subagent import generate_general_query_email
from Agents.sub_agent.permission_subagent import generate_permission_email

# --- 2. Import Brain Agent ---
from Agents.brain_agent import classify_intent

load_dotenv()

print("\n==============================================")
print(" 🚀 GEEKHAVEN INTENT DISPATCHER (Google Gen AI)")
print("==============================================\n")

while True:
    user_request = input("Enter your request (type 'exit' to quit): ")

    if user_request.lower().strip() == "exit":
        print("\nExiting... Goodbye! 👋")
        break

    print("\n🔍 Analyzing intent...")

    # ---------------------------
    # 1) RUN BRAIN AGENT
    # ---------------------------
    # The function now returns the string directly.
    brain_response = classify_intent(user_request)

    # FIX: Direct assignment. No .get() needed.
    output_string = brain_response

    # ---------------------------
    # 2) PARSE INTENT + REASON
    # ---------------------------
    intent_match = re.search(r"INTENT:\s*([^\n]+)", output_string, re.IGNORECASE)
    reason_match = re.search(r"REASON:\s*([^\n]+)", output_string, re.IGNORECASE)

    intent_category_raw = intent_match.group(1).strip() if intent_match else "Unknown"
    reason = reason_match.group(1).strip() if reason_match else "No reason provided."

    # Normalize for comparison
    intent = intent_category_raw.lower().replace(" ", "_").replace("-", "_")

    print("\n================ BRAIN AGENT RESULT ================")
    print(output_string)
    print("----------------------------------------------------")
    print(f"Parsed Intent: {intent_category_raw}")
    print(f"Reason: {reason}")
    print("====================================================\n")

    # ---------------------------
    # 3) DISPATCHER
    # ---------------------------
    recipient = "admin@geekhaven.com"
    subject = f"[AGENT ACTION REQUIRED] Based on: {user_request[:50]}..."
    body = (
        f"The Main Agent classified the request as '{intent_category_raw}'.\n"
        f"Original request: '{user_request}'.\n\n"
        f"Reason: {reason}\n\n"
        "**Note:** This is a template. A second LLM call normally refines content."
    )
    is_approved = False

    try:
        # ---------------- ANNOUNCEMENT ----------------
        if "announcement" in intent:
            recipient = "students@iiita.ac.in"
            subject = "[CRITICAL ACTION] New Announcement Required"
            event_description = body

            run_announcement_generator(
                recipient=recipient,
                subject=subject,
                event_description=event_description,
                is_approved=False
            )

        # ---------------- BUDGET ----------------
        elif "budget" in intent or "finance" in intent:
            recipient = "finance@geekhaven.com"
            subject = "Financial Action: Budget / Expense Inquiry"
            generate_budget_email(recipient, subject, body)

        # ---------------- SPONSOR ----------------
        elif "sponsor" in intent or "sponsorship" in intent:
            recipient = "partnership_leads@external.com"
            subject = "New External Sponsorship Opportunity"
            generate_sponsor_email(recipient, subject, body)

        # ---------------- PERMISSION ----------------
        elif "permission" in intent:
            recipient = "jainnaitik2002@gmail.com"
            subject = "Permission Request Status (Needs Review)"
            is_approved = ("approve" in user_request.lower()) or ("grant" in user_request.lower())
            generate_permission_email(recipient, subject, body, is_approved)

        # ---------------- GENERAL QUERY ----------------
        elif "general_query" in intent or "general" in intent:
            recipient = "user_support@geekhaven.com"
            subject = "Response to General Information Request"
            generate_general_query_email(recipient, subject, body)

        # ---------------- UNKNOWN ----------------
        else:
            print(f"⚠️ Unknown intent '{intent_category_raw}'. No subagent triggered.")

    except Exception as e:
        print(f"💥 DISPATCH ERROR: {e}")

    print("\n--- Dispatch Complete ---\n")