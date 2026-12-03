# automated-meetup-rsvp
Automated Meetup RSVP

This Python script calculates the time until registration for a Meetup.com event opens, waits until exactly 10 seconds past that time, clicks the attend button, and answers any required questions with "Yes".

To automate Meetup RSVPs without the API (which requires a Meetup+ premium subscription), we use Playwright for browser automation. This approach uses a persistent browser context to keep you logged in, waits for the exact registration time, and handles the UI interactions to secure your spot.

**Prerequisites**

Install Playwright and its browser binaries:

```bash
pip install playwright
playwright install chromium
```

**First-Time Setup & Authentication**

1. Run the Python script with `headless=False` (as configured above).
2. The browser will open. Stop the script immediately.
3. Open the newly created `./meetup_session` directory in a normal Chromium browser or keep the automated window open, navigate to Meetup manually, and log into your account. Playwright will save this session state.
4. Run the script again. It will now bypass the login screen automatically and wait for your configured times.

**Practical Considerations**
Platforms actively monitor for sub-second automated RSVPs. Running a headless bot that acts instantly may trigger Cloudflare bot protections, surface a CAPTCHA, or flag your account. Keeping `headless=False` and adding slight randomization to your 10-second delay helps avoid immediate detection.
