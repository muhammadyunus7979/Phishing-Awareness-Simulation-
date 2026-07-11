# Phishing Awareness Simulation

A Flask web application that trains users to recognize phishing emails by simulating realistic (but entirely fake, non-functional) phishing scenarios and explaining the social engineering techniques behind them.

## What It Does

The app walks the user through a series of simulated phishing emails modeled on real-world attack patterns:

- **Fake PayPal security alert** — typosquatted domain, urgency, spoofed link
- **Fake IT helpdesk password reset** — domain impersonation, time pressure
- **Fake CEO gift-card request** — business email compromise (BEC), secrecy tactic
- **Fake delivery notification** — brand impersonation, small-payment lure

For each email, the user selects which elements they believe are red flags. After submitting, the app reveals:
- Which red flags were correctly identified
- Which were missed
- The specific social engineering technique each one demonstrates (e.g. typosquatting, urgency pressure, link spoofing, authority impersonation)

At the end, the user receives an awareness score and can review a summary of phishing best practices.

## Why This Project

Phishing remains one of the most common initial attack vectors in real breaches. Rather than just listing tips, this tool applies them interactively — the same way security awareness training platforms (like KnowBe4 or Proofpoint) work, just built from scratch to demonstrate the underlying concepts.

## Tech Stack

- Python 3
- Flask (routing, sessions, Jinja2 templating)
- HTML/CSS (no JavaScript frameworks — kept intentionally simple)

## Project Structure

```
phishing-awareness-sim/
├── app.py                 # Flask app: routes, scenario data, scoring logic
├── requirements.txt
├── templates/
│   ├── base.html           # Shared layout
│   ├── index.html          # Landing page
│   ├── simulation.html     # Displays each fake email + checklist
│   ├── explanation.html    # Shows correct/missed red flags per email
│   ├── results.html        # Final awareness score
│   └── tips.html           # Phishing best-practices reference
└── static/
    └── style.css
```

## How to Run

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Important Note

This is a **training simulation only**. All emails are fabricated examples for educational purposes:
- No real emails are ever sent
- No links are functional — they are static text styled to look like links
- No real user data is collected or transmitted

This project is intended to demonstrate awareness-training concepts, not to be used to send phishing emails to real people. Actual phishing campaigns (even simulated ones sent to real inboxes) require proper authorization and should use established platforms designed for that purpose.

## Author

Muhammad Yunus
