# automated-meetup-rsvp
Automated Meetup RSVP

This Python script calculates the time until registration for a Meetup.com event opens, waits until exactly 10 seconds past that time, clicks the attend button, and answers any required questions with "Yes".

To automate Meetup RSVPs without the API (which requires a Meetup+ premium subscription), we use Playwright for browser automation. This approach uses a persistent browser context to keep you logged in, waits for the exact registration time, and handles the UI interactions to secure your spot.

**Prerequisites**

1. A MeetUp Account
2. Python 3+
3. Install Playwright and its browser binaries:

```bash
pip install playwright
playwright install chromium
```

**First-Time Setup & Authentication**

1. Run the Python script with `headless=False` (as configured initially).
2. Your Chrome browser will open. Login to Meetup. This will save your login session locally to the `./meetup_session` directory 
3. Kill the script execution.
4. Update the script parameters with your event details and requested registration times. Update the script to use `headless=True` have it run in the background.
5. Run the script again. It will now bypass the login screen automatically and wait for your configured times.

**Practical Considerations**
Platforms actively monitor for sub-second automated RSVPs. Running a headless bot that acts instantly may trigger Cloudflare bot protections, surface a CAPTCHA, or flag your account. Keeping `headless=False` and adding slight randomization to your 10-second delay helps avoid immediate detection.
