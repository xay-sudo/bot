import hashlib
import json
import os
from datetime import date, datetime
from dateutil.relativedelta import relativedelta

# --- CONFIGURATION ---

# This key MUST be changed to a long, random, and secret string.
# It must be the SAME across your main app, your standalone manager, and the bot.
SECRET_KEY = "ChangeThisToA_VeryLong_And_Random_String_Of_Characters_!@#$%^&*"

LICENSE_FILE = "licenses.json"


def generate_and_save_license(hwid: str, customer_note: str, duration_value: int, duration_unit: str) -> str | None:
    """
    Generates a license key for a specified duration, saves it, and returns the key.

    Args:
        hwid (str): The user's hardware ID.
        customer_note (str): A note, e.g., the user's Telegram ID and name.
        duration_value (int): The number for the duration (e.g., 1, 3, 6).
        duration_unit (str): The unit for the duration ('months', 'years', or 'lifetime').

    Returns:
        str: The generated license key, or None if an error occurs.
    """
    if not hwid:
        return None

    # --- Calculate Expiration Date ---
    today = date.today()
    exp_date = None

    if duration_unit == 'lifetime':
        exp_date = date(9999, 12, 31)
    elif duration_unit == 'months':
        exp_date = today + relativedelta(months=duration_value)
    elif duration_unit == 'years':
        exp_date = today + relativedelta(years=duration_value)
    else:
        print(f"Error: Invalid duration unit '{duration_unit}'")
        return None  # Invalid unit provided

    exp_date_str = exp_date.strftime("%Y-%m-%d")

    # --- Generate Key ---
    data_to_hash = f"{hwid}:{exp_date_str}:{SECRET_KEY}"
    hashed_part = hashlib.sha256(data_to_hash.encode()).hexdigest()
    final_key = f"{exp_date_str}:{hashed_part}"

    # --- Save License Record ---
    licenses = []
    if os.path.exists(LICENSE_FILE):
        try:
            with open(LICENSE_FILE, 'r') as f:
                licenses = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            licenses = []

    # Remove any existing license for this HWID to avoid duplicates
    licenses = [lic for lic in licenses if lic.get('hwid') != hwid]

    new_record = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "customer": customer_note,
        "hwid": hwid,
        "key": final_key,
        "status": "active"
    }
    licenses.append(new_record)

    try:
        with open(LICENSE_FILE, 'w') as f:
            json.dump(licenses, f, indent=4)
        return final_key
    except Exception as e:
        print(f"Error saving license file: {e}")
        return None