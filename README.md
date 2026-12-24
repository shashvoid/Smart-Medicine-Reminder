# MediTrack — Smart Medicine Reminder and Expiry Tracking

A student mini-project built with Django and SQLite. Features include accounts, medicine CRUD, daily schedules, dose logging, expiry alerts, low-stock alerts, and browser notifications while the dashboard is open.

## Requirements
- Python 3.10 or newer
- VS Code (recommended)
- A modern browser

## Windows setup (PowerShell)
1. Extract `smart_medicine_reminder.zip`.
2. Open the extracted `smart_medicine_reminder` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt instead:
   ```bat
   .venv\Scripts\activate.bat
   ```

5. Install Django:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Create the database tables:

   ```powershell
   python manage.py makemigrations reminders
   python manage.py migrate
   ```

7. (Optional) Create an admin account:

   ```powershell
   python manage.py createsuperuser
   ```

8. Start the local server:

   ```powershell
   python manage.py runserver
   ```

9. Open these addresses in your browser:
   - App: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

10. Create an account, then choose **Add medicine**.

## Example medicine
- Name: Vitamin D (example only)
- Dosage: Follow label / clinician instructions
- Start date: today
- Reminder times: `08:00,20:00`
- Expiry date: optional
- Stock quantity: `10`
- Low-stock threshold: `5`

This example is only for testing the software. Do not use it as a medication recommendation.

## Browser notifications
Click **Enable browser alerts** on the dashboard and allow notifications. The dashboard must remain open in the browser, and the computer must remain awake for best results. Browser notifications are not a guaranteed background alarm. Reliable notifications when the browser is closed require an external scheduler/notification service and deployment configuration.

## Important limitations and safety
- This is an educational project, not a medical device. It does not recommend doses, diagnose conditions, or replace a clinician/pharmacist.
- Enter medicine and dosage information according to the instructions from your healthcare professional.
- Do not rely on this prototype for critical medication alarms.
- Data is stored locally in `db.sqlite3`; back up this file if needed.
- Before deploying publicly: set `DEBUG = False`, use a strong secret key from environment variables, configure `ALLOWED_HOSTS`, enable HTTPS, and review security/privacy requirements.

## Folder structure
```text
smart_medicine_reminder/
├── manage.py
├── requirements.txt
├── README.md
├── medicine_project/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── reminders/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── apps.py
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── registration/
│   └── reminders/
└── static/
    ├── css/style.css
    └── js/app.js
```


## Upgrade features
### Stock management
When a dose is first marked **Taken**, stock decreases by one. A duplicate click does not reduce stock again. A medicine with zero stock cannot be marked taken until its stock count is updated.

### WhatsApp reminders (Twilio setup required)
1. Create/configure a Twilio account and enable a WhatsApp sender (sandbox for testing, or approved production sender). Follow Twilio's opt-in and template rules.
2. Set these environment variables in the same terminal that runs Django: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM`. The sender value may be `whatsapp:+14155238886` for a sandbox if Twilio provides that sender for your account.
3. Log in to MediTrack → Settings, enter the recipient phone in international format such as `+919876543210`, and enable WhatsApp reminders. Recipients may need to join/opt in to the Twilio sandbox.
4. Test once manually when a medicine reminder time matches the current local time: `python manage.py send_whatsapp_reminders`.
5. For automatic reminders, configure Windows Task Scheduler to run the command every minute using your project's `.venv\Scripts\python.exe`, with the project folder as **Start in**. The command sends at most one WhatsApp message per medicine/date/time. Delivery depends on Twilio setup, account status, consent, and applicable WhatsApp rules.

Example PowerShell environment variables (use your own real credentials; never commit them):
```powershell
$env:TWILIO_ACCOUNT_SID = "your_account_sid"
$env:TWILIO_AUTH_TOKEN = "your_auth_token"
$env:TWILIO_WHATSAPP_FROM = "whatsapp:+14155238886"
```

## Upgrade installation / migrations
After replacing/updating the project files, run:
```powershell
python -m pip install -r requirements.txt
python manage.py makemigrations reminders
python manage.py migrate
python manage.py runserver
```
The new `UserProfile` and `ReminderDelivery` tables are created by migrations. Existing medicines and dose history are preserved.

## SMS reminders via Twilio

1. Create a Twilio account and configure an SMS-capable sender for the destination country. Keep your Account SID and Auth Token private.
2. In the same PowerShell terminal used to run Django, set environment variables (replace the placeholders):

   ```powershell
   $env:TWILIO_ACCOUNT_SID = "your_account_sid"
   $env:TWILIO_AUTH_TOKEN = "your_auth_token"
   $env:TWILIO_SMS_FROM = "+12345678900"
   ```

   Use the exact sender value provided/configured by Twilio. These environment variables last only for that terminal session.
3. Install the added dependency and migrate the database:

   ```powershell
   python -m pip install -r requirements.txt
   python manage.py makemigrations reminders
   python manage.py migrate
   ```

4. Log in, open **Reminder settings**, enter your phone in international format (for example `+919876543210`), and enable SMS.
5. Send one test SMS to a phone you own or have permission to contact:

   ```powershell
   python manage.py send_test_sms --to +919876543210
   ```

6. To send scheduled reminders, set each medicine's reminder times, then run:

   ```powershell
   python manage.py send_sms_reminders
   ```

   This command checks the current minute only. For automatic reminders, use Windows Task Scheduler to run it every minute while the computer/server is on. The database records prevent a medicine/time slot from being submitted twice.

### SMS delivery in India

Twilio's India routes and sender requirements vary by route. Its current India SMS guidelines state that domestic traffic requires DLT entity/sender/template registration; international traffic has different sender and delivery behavior. Check the current Twilio India SMS guidelines before expecting delivery to an Indian number: https://www.twilio.com/en-us/guidelines/in/sms . Trial accounts may also have destination verification or other limits. A successful API submission does not guarantee delivery; check Twilio message logs for final status.

