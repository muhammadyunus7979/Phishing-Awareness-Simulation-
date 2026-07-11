"""
Phishing Awareness Simulation
Author: Muhammad Yunus

A training tool that shows simulated (fake, non-functional) phishing emails
and asks the user to spot the red flags, then explains the social
engineering techniques used. Educational use only — no real emails are
sent, no real links are functional.
"""

from flask import Flask, render_template, request, session, redirect, url_for
import json
import os

app = Flask(__name__)
app.secret_key = "phishing-awareness-demo-secret-key"  # fine for a local demo

# ---------------------------------------------------------------------
# Simulated phishing email scenarios
# Each has: red flags (things that indicate it's phishing) and the
# social engineering technique each flag demonstrates.
# ---------------------------------------------------------------------
SCENARIOS = [
    {
        "id": 1,
        "sender_name": "PayPal Security",
        "sender_email": "service@paypa1-secure.com",
        "subject": "Urgent: Your account has been limited",
        "body": (
            "Dear Customer,\n\n"
            "We have detected unusual activity on your account. Your account "
            "has been temporarily limited. To restore full access, please "
            "verify your information immediately by clicking the link below.\n\n"
            "[Verify My Account Now]\n\n"
            "If you do not verify within 24 hours, your account will be "
            "permanently suspended.\n\n"
            "Thank you,\nPayPal Security Team"
        ),
        "link_display": "https://www.paypal.com/verify",
        "link_actual": "http://paypa1-secure.com/phish/login",
        "red_flags": [
            {"flag": "sender_domain", "text": "Sender domain is 'paypa1-secure.com' (note the '1' instead of 'l'), not paypal.com", "technique": "Typosquatting / domain spoofing"},
            {"flag": "urgency", "text": "Creates urgency with a 24-hour deadline and threat of suspension", "technique": "Urgency & fear-based pressure"},
            {"flag": "generic_greeting", "text": "Uses 'Dear Customer' instead of your actual name", "technique": "Generic/impersonal greeting (mass phishing indicator)"},
            {"flag": "mismatched_link", "text": "Displayed link text doesn't match the actual destination URL", "technique": "Link spoofing / masked URL"},
        ],
    },
    {
        "id": 2,
        "sender_name": "IT Support Desk",
        "sender_email": "helpdesk@company-it-support.net",
        "subject": "Action Required: Password Expires Today",
        "body": (
            "Hello,\n\n"
            "Your company email password will expire today. To avoid losing "
            "access to your mailbox, please update your password using the "
            "secure link below within the next 2 hours.\n\n"
            "[Update Password]\n\n"
            "This is an automated message from IT Support.\n\n"
            "IT Support Desk"
        ),
        "link_display": "https://mail.yourcompany.com/reset",
        "link_actual": "http://company-it-support.net/reset-creds",
        "red_flags": [
            {"flag": "sender_domain", "text": "Sender is from 'company-it-support.net', an external domain unlikely to be your real IT department", "technique": "Domain impersonation"},
            {"flag": "urgency", "text": "Extremely short 2-hour deadline to force a hasty decision", "technique": "Urgency & time pressure"},
            {"flag": "generic_greeting", "text": "Generic 'Hello' with no name or employee ID", "technique": "Generic/impersonal greeting"},
            {"flag": "mismatched_link", "text": "Link claims to go to your company mail portal but actually points elsewhere", "technique": "Link spoofing / masked URL"},
        ],
    },
    {
        "id": 3,
        "sender_name": "CEO - Robert Hail",
        "sender_email": "robert.hail@companymail-corp.com",
        "subject": "Quick favor - are you available?",
        "body": (
            "Hi,\n\n"
            "Are you at your desk? I need you to handle something for me "
            "urgently but I'm stuck in a meeting and can't talk right now. "
            "I need you to purchase gift cards for a client appreciation "
            "event and send me the codes. Keep this between us for now, "
            "I'll explain later.\n\n"
            "Let me know ASAP.\n\n"
            "Robert"
        ),
        "link_display": None,
        "link_actual": None,
        "red_flags": [
            {"flag": "sender_domain", "text": "Sender domain 'companymail-corp.com' looks close to but isn't the real company domain", "technique": "Executive/CEO impersonation (Business Email Compromise)"},
            {"flag": "urgency", "text": "Demands an immediate, urgent response with no time to verify", "technique": "Urgency & authority pressure"},
            {"flag": "secrecy", "text": "Explicitly asks to keep the request secret", "technique": "Isolation / secrecy tactic to prevent verification"},
            {"flag": "unusual_request", "text": "Unusual request (buying gift cards) that bypasses normal purchase/approval processes", "technique": "Out-of-band, process-bypassing request"},
        ],
    },
    {
        "id": 4,
        "sender_name": "Delivery Notification",
        "sender_email": "tracking@fedex-delivery-update.com",
        "subject": "Your package could not be delivered",
        "body": (
            "We attempted to deliver your package today but were unable to "
            "complete delivery. A small redelivery fee of $1.99 is required "
            "to reschedule. Please confirm your details and pay the fee "
            "within 48 hours or your package will be returned to sender.\n\n"
            "[Confirm Delivery Details]\n\n"
            "Thank you for choosing our service."
        ),
        "link_display": "https://www.fedex.com/redelivery",
        "link_actual": "http://fedex-delivery-update.com/pay",
        "red_flags": [
            {"flag": "sender_domain", "text": "Sender domain 'fedex-delivery-update.com' is not an official FedEx domain", "technique": "Brand/domain impersonation"},
            {"flag": "small_payment", "text": "Asks for a small, easy-to-approve payment — a common tactic to harvest card details", "technique": "Low-friction payment lure"},
            {"flag": "urgency", "text": "48-hour deadline pressures quick action", "technique": "Urgency & time pressure"},
            {"flag": "mismatched_link", "text": "Displayed link doesn't match the real destination", "technique": "Link spoofing / masked URL"},
        ],
    },
]

TOTAL_FLAGS = sum(len(s["red_flags"]) for s in SCENARIOS)


@app.route("/")
def index():
    session["score"] = 0
    session["total"] = 0
    session["current"] = 0
    return render_template("index.html", scenario_count=len(SCENARIOS))


@app.route("/simulate")
def simulate():
    current = session.get("current", 0)
    if current >= len(SCENARIOS):
        return redirect(url_for("results"))
    scenario = SCENARIOS[current]
    return render_template("simulation.html", scenario=scenario,
                            index=current + 1, total=len(SCENARIOS))


@app.route("/submit", methods=["POST"])
def submit():
    current = session.get("current", 0)
    scenario = SCENARIOS[current]
    selected = request.form.getlist("flags")

    correct_flags = {rf["flag"] for rf in scenario["red_flags"]}
    selected_set = set(selected)

    correct_selected = selected_set & correct_flags
    incorrect_selected = selected_set - correct_flags

    session["score"] = session.get("score", 0) + len(correct_selected)
    session["total"] = session.get("total", 0) + len(correct_flags)
    session["current"] = current + 1

    return render_template(
        "explanation.html",
        scenario=scenario,
        correct_selected=correct_selected,
        incorrect_selected=incorrect_selected,
        missed=correct_flags - selected_set,
        is_last=(current + 1 >= len(SCENARIOS)),
    )


@app.route("/results")
def results():
    score = session.get("score", 0)
    total = session.get("total", TOTAL_FLAGS)
    percentage = round((score / total) * 100) if total else 0
    return render_template("results.html", score=score, total=total, percentage=percentage)


@app.route("/tips")
def tips():
    return render_template("tips.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
