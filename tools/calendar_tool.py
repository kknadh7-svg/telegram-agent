import datetime
import re
from tools.google_services import get_service


def format_time(dt_str):
    if not dt_str:
        return "All Day"

    dt = datetime.datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    ist = dt + datetime.timedelta(hours=5, minutes=30)
    return ist.strftime("%I:%M %p")


def get_events(date):
    try:
        service = get_service("calendar")

        start = datetime.datetime.combine(date, datetime.time.min).isoformat() + "Z"
        end = datetime.datetime.combine(date, datetime.time.max).isoformat() + "Z"

        events = service.events().list(
            calendarId="primary",
            timeMin=start,
            timeMax=end,
            singleEvents=True,
            orderBy="startTime",
        ).execute().get("items", [])

        if not events:
            return f"📭 No events for {date}"

        output = f"📅 {date.strftime('%B %d, %Y')}\n\n"

        for event in events:
            start_time = event["start"].get("dateTime", event["start"].get("date"))
            summary = event.get("summary", "")
            description = event.get("description", "")

            output += f"🕘 {format_time(start_time)} – {summary}\n"

            if description:
                output += f"📝 {description}\n"

            output += "\n"

        return output

    except Exception as e:
        print(e)
        return "❌ Calendar error"


def create_event(text):
    try:
        service = get_service("calendar")
        text_lower = text.lower()

        # 📅 DATE
        date = datetime.date.today()
        if "tomorrow" in text_lower:
            date += datetime.timedelta(days=1)

        # ==============================
        # ⏱️ TIME RANGE (5pm to 7pm)
        # ==============================
        range_match = re.search(r'(\d{1,2})(am|pm)\s?to\s?(\d{1,2})(am|pm)', text_lower)

        if range_match:
            start_hour = int(range_match.group(1))
            start_ampm = range_match.group(2)

            end_hour = int(range_match.group(3))
            end_ampm = range_match.group(4)

            if start_ampm == "pm" and start_hour != 12:
                start_hour += 12
            if end_ampm == "pm" and end_hour != 12:
                end_hour += 12

            start = datetime.datetime.combine(date, datetime.time(start_hour, 0))
            end = datetime.datetime.combine(date, datetime.time(end_hour, 0))

        else:
            # ==============================
            # ⏱️ SINGLE TIME
            # ==============================
            match = re.search(r'(\d{1,2})(:\d{2})?\s?(am|pm)', text_lower)

            if not match:
                return "❌ Please specify time"

            hour = int(match.group(1))
            minute = int(match.group(2)[1:]) if match.group(2) else 0
            am_pm = match.group(3)

            if am_pm == "pm" and hour != 12:
                hour += 12
            if am_pm == "am" and hour == 12:
                hour = 0

            start = datetime.datetime.combine(date, datetime.time(hour, minute))

            # ==============================
            # ⏱️ DURATION (2 hours)
            # ==============================
            duration_match = re.search(r'(\d+)\s?hour', text_lower)

            if duration_match:
                hours = int(duration_match.group(1))
                end = start + datetime.timedelta(hours=hours)
            else:
                end = start + datetime.timedelta(hours=1)

        # ==============================
        # 🧠 TITLE CLEAN
        # ==============================
        title = re.sub(r"(schedule|meeting|call|book|appointment)", "", text, flags=re.I)
        title = re.sub(r"(tomorrow|today|\d.*(am|pm))", "", title, flags=re.I).strip()

        if not title:
            title = "Meeting"

        event = {
            "summary": title,
            "description": text,
            "start": {"dateTime": start.isoformat(), "timeZone": "Asia/Kolkata"},
            "end": {"dateTime": end.isoformat(), "timeZone": "Asia/Kolkata"},
        }

        service.events().insert(calendarId="primary", body=event).execute()

        return f"✅ Event created: {title} ({start.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')})"

    except Exception as e:
        print("CREATE ERROR:", e)
        return "❌ Failed to create event"


def delete_event(text):
    try:
        service = get_service("calendar")
        text_lower = text.lower()

        # 📅 DATE
        date = datetime.date.today()
        if "tomorrow" in text_lower:
            date += datetime.timedelta(days=1)

        # ⏱️ EXTRACT TIME
        time_match = re.search(r'(\d{1,2})(am|pm)', text_lower)

        target_hour = None
        if time_match:
            hour = int(time_match.group(1))
            am_pm = time_match.group(2)

            if am_pm == "pm" and hour != 12:
                hour += 12
            if am_pm == "am" and hour == 12:
                hour = 0

            target_hour = hour

        start = datetime.datetime.combine(date, datetime.time.min).isoformat() + "Z"
        end = datetime.datetime.combine(date, datetime.time.max).isoformat() + "Z"

        events = service.events().list(
            calendarId="primary",
            timeMin=start,
            timeMax=end,
            singleEvents=True,
            orderBy="startTime"
        ).execute().get("items", [])

        if not events:
            return "📭 No events found"

        best_match = None

        for event in events:
            start_time = event["start"].get("dateTime", "")
            summary = event.get("summary", "").lower()

            # ⏱️ Extract event hour
            event_hour = None
            if "T" in start_time:
                event_hour = int(start_time.split("T")[1].split(":")[0])

            # 🎯 MATCH SCORE
            score = 0

            if target_hour is not None and event_hour == target_hour:
                score += 2  # strong match

            if any(word in summary for word in text_lower.split()):
                score += 1

            if score >= 2:
                best_match = event
                break

        if best_match:
            service.events().delete(
                calendarId="primary",
                eventId=best_match["id"]
            ).execute()

            return f"🗑️ Deleted: {best_match.get('summary')}"

        return "❌ No exact matching event found"

    except Exception as e:
        print("DELETE ERROR:", e)
        return "❌ Failed to delete event"
