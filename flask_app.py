from flask import Flask, abort
import json

# --- IMPORTANT: CONFIGURATION ---
# Replace with your PythonAnywhere username
PYTHONANYWHERE_USERNAME = "YourPythonAnywhereUsername"
REMINDERS_FILE_PATH = f"/home/{PYTHONANYWHERE_USERNAME}/reminders.json"

app = Flask(__name__)

@app.route('/complete/<reminder_id>')
def complete_reminder(reminder_id):
    try:
        with open(REMINDERS_FILE_PATH, 'r') as f:
            reminders = json.load(f)

        reminder_found = False
        for reminder in reminders:
            if reminder['id'] == reminder_id:
                # For monthly tasks, we mark it done. For one-time, it's already done.
                if reminder['type'] == 'monthly':
                   reminder['status'] = 'done'
                reminder_found = True
                break
        
        if not reminder_found:
            return "Error: Reminder ID not found!", 404

        with open(REMINDERS_FILE_PATH, 'w') as f:
            json.dump(reminders, f, indent=2)
        
        return f"<h1>Success!</h1><p>Reminder '{reminder_id}' has been marked as complete for this period.</p>"

    except Exception as e:
        return f"An error occurred: {e}", 500