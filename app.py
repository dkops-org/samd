import json
import logging
import os
import socket
import time
from datetime import datetime, timezone

import boto3
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFProtect

try:
    from cloudwatch_logger import CloudWatchLogger
except ImportError:
    CloudWatchLogger = None


def create_app():
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "change-this-before-deployment"),
        MAX_CONTENT_LENGTH=32 * 1024,
        SES_SOURCE=os.environ.get("SES_SOURCE", ""),
        SES_TO=os.environ.get("SES_TO", ""),
        SITE_NAME="Midnight Sun Market",
    )

    CSRFProtect(app)
    logging.basicConfig(level=logging.INFO)
    fallback_logger = logging.getLogger("samd")

    def get_cwl():
        if CloudWatchLogger is None:
            return None
        date_utc = time.strftime("%F", time.gmtime())
        env_name = os.getenv("ENV_4444L") or "loca"
        try:
            return CloudWatchLogger(
                group_name=f"samd-{env_name}",
                stream_name=f"{date_utc}_{socket.gethostname()}",
            )
        except Exception:
            fallback_logger.exception("Could not initialize CloudWatchLogger")
            return None

    def log(message):
        logger = get_cwl()
        if logger:
            try:
                logger.log_message(message)
                return
            except Exception:
                fallback_logger.exception("CloudWatch logging failed")
        fallback_logger.info(message)

    def clean(value, limit):
        return " ".join((value or "").strip().split())[:limit]

    @app.before_request
    def log_page_request():
        log(
            f"request path={request.path!r} method={request.method} "
            f"remote_addr={request.remote_addr!r}"
        )

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.route("/contact", methods=["GET", "POST"])
    def contact():
        if request.method == "GET":
            return render_template("contact.html")

        if request.form.get("website", "").strip():
            log("contact rejected reason=honeypot")
            return redirect(url_for("contact", sent="1"))

        name = clean(request.form.get("name"), 100)
        email = clean(request.form.get("email"), 254)
        phone = clean(request.form.get("phone"), 40)
        location = clean(request.form.get("location"), 120)
        shopping_needs = clean(request.form.get("shopping_needs"), 120)
        delivery_timing = clean(request.form.get("delivery_timing"), 80)
        message = (request.form.get("message") or "").strip()[:5000]

        data = {
            "name": name,
            "email": email,
            "phone": phone,
            "location": location,
            "shopping_needs": shopping_needs,
            "delivery_timing": delivery_timing,
            "message": message,
        }

        errors = []
        if not name:
            errors.append("Please enter your name.")
        if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            errors.append("Please enter a valid email address.")
        if not message:
            errors.append("Please tell us what you are looking for.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("contact.html", values=request.form), 400

        # Preserve the validated enquiry before attempting email delivery.
        log(f"form received: {json.dumps(data, ensure_ascii=False)}")

        source = app.config["SES_SOURCE"]
        destination = app.config["SES_TO"]
        if not source or not destination:
            log("contact delivery failed reason=missing_SES_SOURCE_or_SES_TO")
            flash("The enquiry service is not configured yet. Please try again later.", "error")
            return render_template("contact.html", values=request.form), 503

        body = "\n".join([
            "New StoreAtMyDoor.ca enquiry — Midnight Sun Market",
            "",
            f"Name: {name}",
            f"Email: {email}",
            f"Phone: {phone or '(not provided)'}",
            f"Location: {location or '(not provided)'}",
            f"Shopping needs: {shopping_needs or '(not specified)'}",
            f"Delivery timing: {delivery_timing or '(not specified)'}",
            "",
            "Details:",
            message,
            "",
            f"Received: {datetime.now(timezone.utc).isoformat()}",
        ])

        try:
            ses = boto3.client("ses", region_name=os.getenv("AWS_REGION") or "ca-central-1")
            response = ses.send_email(
                Source=source,
                Destination={"ToAddresses": [destination]},
                Message={
                    "Subject": {"Data": "StoreAtMyDoor.ca enquiry", "Charset": "UTF-8"},
                    "Body": {"Text": {"Data": body, "Charset": "UTF-8"}},
                },
                ReplyToAddresses=[email],
            )
            log(f"contact delivered ok message_id={response.get('MessageId', 'unknown')}\n{body}")
            return render_template("contact.html", submitted=True), 200

        except Exception as exc:
            log(f"contact delivery error type={type(exc).__name__} detail={str(exc)[:500]!r}")
            flash("Sorry, your enquiry could not be sent. Please try again shortly.", "error")
            return render_template("contact.html", values=request.form), 502

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "samd"}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.getenv("SAMD_HOST") or "127.0.0.1",
        port=int(os.getenv("SAMD_PORT") or 5000),
        debug=bool(int(os.getenv("SAMD_DEBUG") or 0)),
    )
