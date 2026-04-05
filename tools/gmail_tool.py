from tools.google_services import get_service


def get_emails():
    service = get_service("gmail")

    results = service.users().messages().list(
        userId="me", maxResults=5
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        return "📭 No emails found."

    output = "📧 Latest Emails:\n"

    for msg in messages:
        m = service.users().messages().get(
            userId="me", id=msg["id"]
        ).execute()

        headers = m["payload"]["headers"]

        subject = next(
            (h["value"] for h in headers if h["name"] == "Subject"), "No subject"
        )

        output += f"• {subject}\n"

    return output
