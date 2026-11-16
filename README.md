# Customer Reply Drafter

Customer Reply Drafter helps small Nairobi businesses respond to WhatsApp
complaints with a calm, professional draft. Paste a customer message, select
**Generate Reply**, and review the suggested response before sending it.

The AI is instructed to acknowledge the issue, respond politely, avoid blame
and unsupported promises, and offer a practical next step. It does not send
messages on the business's behalf.

## Live Demo

The live URL will be added after the Render service is connected and deployed.

## Who it helps

- **Shops:** acknowledge a wrong, missing, or delayed order and ask for an order
  reference.
- **Couriers:** respond to a delayed parcel or delivery dispute and request a
  tracking number.
- **Airbnbs:** respond to cleanliness, check-in, or amenity concerns and ask
  for the booking details needed to investigate.
- **Restaurants:** respond to food quality, delivery, or service complaints
  without making a promise the team has not approved.

## Run locally

You need Python 3.10 or later and an Anthropic API key.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "your-key"
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). To use a different model,
set `ANTHROPIC_MODEL`; it defaults to `claude-haiku-4-5-20251001`.

## Deploy on Render

The included `render.yaml` configures a Free web service with Gunicorn and
Render's assigned `PORT`. Connect this repository to Render as a Blueprint,
then enter `ANTHROPIC_API_KEY` in the Render dashboard when prompted. The model
is configurable through `ANTHROPIC_MODEL`. Never commit an API key to the
repository.

The reply endpoint sends the complaint text to Anthropic to generate a draft.
Do not paste payment-card details or other highly sensitive personal
information. Review each response for accuracy and consistency with your
business policy before sending.

## Branded client version

An indicative price for a branded setup, business-specific wording, and
deployment is **KES 25,000 once**. Basic hosting checks and support are
**KES 4,000 per month**. Anthropic usage is billed separately at cost and
depends on how many replies the business generates.

Maintained by **Leadbeat777**.
