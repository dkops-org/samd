# StoreAtMyDoor.ca — Midnight Sun Market

A Flask starter site based on the supplied Midnight Sun Market flyer and the uploaded ShedMaker Flask plumbing.

## Included
- Responsive homepage and delivery enquiry page
- Contact form with Flask-WTF CSRF protection and honeypot
- Validation and pre-delivery JSON enquiry logging
- AWS SES email notification to `SES_TO`; visitor email is used as Reply-To
- CloudWatch logging through the supplied local `cloudwatch_logger.py`
- `/health` endpoint
- Supplied flyer included at `static/midnight-sun-market-flyer.webp`

## Local setup
```bash
python3 -m venv .venv3
. .venv3/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Export values from .env in your shell or load them with your preferred environment manager.
make run
```

## Run with Gunicorn
The uploaded Makefile and Gunicorn configuration are retained. They use `SHEDMAKER_PORT` and the process name `shedmaker` as inherited conventions; change those labels to StoreAtMyDoor if desired. The Flask app itself uses `STOREATMYDOOR_PORT` for its development server.

## SES / AWS
Set `SES_SOURCE` to a verified SES sender and `SES_TO` to the destination inbox. Ensure the AWS identity has `ses:SendEmail`, and CloudWatch permissions for the supplied logger. `AWS_REGION` defaults to `ca-central-1` in the app.

## Before production
- Set a strong `FLASK_SECRET_KEY`.
- Set `SES_SOURCE` and `SES_TO`.
- Verify the sending domain and configure SPF/DKIM/DMARC as appropriate.
- Review local delivery area and the exact meaning/conditions of “Delivery from $0”.
- Configure DNS/Tunnel to route `storeatmydoor.ca` (and optionally `www.storeatmydoor.ca`) to the Gunicorn listener.
- Replace the example SES addresses.
