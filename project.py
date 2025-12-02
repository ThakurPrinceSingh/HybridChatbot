import tkinter as tk
from tkinter import scrolledtext
import google.generativeai as genai
import re
import string
from datetime import datetime
import pytz


# --- Rule-based pairs (pattern + response) ---
pairs = {
    r"\bhi\b|\bhello\b": "Hello! How can I help you?",
    r"my name is (.*)": "Nice to meet you, {0}.",
    r"\bbye\b": "Goodbye! See you later!"
}

# --- Normalize + match user input ---
def check_rules(user_input):
    cleaned = user_input.lower().translate(str.maketrans("", "", string.punctuation))
    for pattern, response in pairs.items():
        match = re.search(pattern, cleaned)
        if match:
            if match.groups():
                return response.format(*match.groups())
            else:
                return response
    return None

# --- Time response based on country ---
def get_time_by_country(user_input):
    country_timezones = {
        "india": "Asia/Kolkata",
        "usa": "America/New_York",
        "canada": "America/Toronto",
        "uk": "Europe/London",
        "germany": "Europe/Berlin",
        "australia": "Australia/Sydney",
        "japan": "Asia/Tokyo",
        "china": "Asia/Shanghai",
        "russia": "Europe/Moscow",
        "uae": "Asia/Dubai"
    }

    for country, tz_name in country_timezones.items():
        if country in user_input.lower():
            tz = pytz.timezone(tz_name)
            now = datetime.now(tz)
            time_12hr = now.strftime("%I:%M:%S %p")
            time_24hr = now.strftime("%H:%M:%S")
            date = now.strftime("%A, %B %d, %Y")
            return (
                f"The current time in {country.title()} is:\n\n"
                f"**{time_12hr}** (or {time_24hr})\n"
                f"on {date}.\n"
                f"Timezone: {tz_name}"
            )
    return None

# --- Configure Gemini 
genai.configure(api_key="AIzaSyC7GmfMtLnU7vX8BLfj_D76PNnOoOpO8Gc")  # Replace with your actual key
model = genai.GenerativeModel("gemini-2.5-flash") 

# --- GUI Setup ---
bot = tk.Tk()
bot.title(" THAKUR")
bot.geometry("400x550")
bot.config(background="#50ebeb")

chat_display = scrolledtext.ScrolledText(bot, font=("roboto", 12), bg="#d2d7d9")
chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
chat_display.config(state="disabled")

input_frame = tk.Frame(bot, bg="#3fc4f0")
input_frame.pack(pady=10)

user_entry = tk.Entry(input_frame, font=("roboto", 12), width=25)
user_entry.pack(side="left", padx=(10, 5))

# --- Main Chat Function ---
def chatbot():
    msg = user_entry.get().strip()
    if not msg:
        return

    chat_display.config(state="normal")
    chat_display.insert(tk.END, "You: " + msg + "\n")
    user_entry.delete(0, tk.END)

    # Rule-based response first
    reply = check_rules(msg)

    # Time query override (only if no rule matched)
    if not reply and "time" in msg.lower():
        reply = get_time_by_country(msg)

    # If no rule matched and not a time query, use Gemini
    if not reply:
        try:
            response = model.generate_content(msg)
            reply = response.text.strip()
        except Exception as e:
            reply = f"[Gemini Error]: {str(e)}"

    chat_display.insert(tk.END, "Bot: " + reply + "\n\n")
    chat_display.config(state="disabled")
    chat_display.yview(tk.END)

# --- Send Button ---
send_btn = tk.Button(input_frame, text="Send", command=chatbot, bg="#0C0E0D", fg="white")
send_btn.pack(side="left", padx=(5, 10))




bot.mainloop()


