from datetime import datetime


def get_current_datetime() -> str:
    """Get the current local date and time."""
    now = datetime.now().astimezone().strftime("%A, %d %B %Y, %H:%M")
    return f"Today's date and current time: {now}. Tell the user this in your answer."