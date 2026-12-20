import re
import asyncio
from datetime import datetime, timedelta
from playwright.async_api import async_playwright

# Configure your target events here.
# Use EITHER:
#   - "day_of_week": 0=Monday, 1=Tuesday, 2=Wednesday, 3=Thursday, 4=Friday, 5=Saturday, 6=Sunday
#   - "date": "YYYY-MM-DD" for a specific calendar date
EVENTS = [
    {
        "group": "meetup-com-coed2010football",
        "event_id": "316143071",
        "day_of_week": 2,
        "hour": 21,
        "minute": 30,
    },
	
    {
        "group": "rhode-island-soccer",
        "event_id": "317316239",
        "date": "2026-12-25",
        "hour": 15,
        "minute": 6,
    },

]


def get_registration_time(event):
    target_hour = event["hour"]
    target_minute = event["minute"]
    target_second = event.get("second", 5) # Registration will occur 5 seconds after the assigned event time.

    if "date" in event:
        base_date = datetime.strptime(event["date"], "%Y-%m-%d")
        return base_date.replace(
            hour=target_hour,
            minute=target_minute,
            second=target_second,
            microsecond=0,
        )

    if "day_of_week" in event:
        now = datetime.now()
        target_day = event["day_of_week"]
        days_ahead = target_day - now.weekday()
        if days_ahead < 0 or (
            days_ahead == 0
            and (
                now.hour > target_hour
                or (now.hour == target_hour and now.minute >= target_minute)
            )
        ):
            days_ahead += 7

        return now.replace(
            hour=target_hour,
            minute=target_minute,
            second=target_second,
            microsecond=0,
        ) + timedelta(days=days_ahead)

    raise ValueError(
        f"Event {event['event_id']} must specify either 'date' or 'day_of_week'."
    )

async def process_event(context, event):
    url = f"https://www.meetup.com/{event['group']}/events/{event['event_id']}/"
    page = await context.new_page()

    target_time = get_registration_time(event)
    wait_seconds = (target_time - datetime.now()).total_seconds()

    if wait_seconds > 0:
        print(f"[{event['event_id']}] Waiting {wait_seconds:.0f} seconds until {target_time}...")
        await asyncio.sleep(wait_seconds)
    else:
        print(f"[{event['event_id']}] Target time ({target_time}) has already passed; proceeding immediately.")

    print(f"[{event['event_id']}] Navigating to event page...")
    await page.goto(url, wait_until="domcontentloaded")

    try:
        # 1. Match the exact Attend / Join waitlist button
        attend_button = page.get_by_role("button", name=re.compile(r"^(Attend|Join waitlist)$", re.I)).first
        await attend_button.wait_for(state="visible", timeout=15000)
        await attend_button.click()

        # 2. If a modal/dialog appears (with OR without a textarea), fill any textarea and click Submit/Confirm
        submit_button = page.get_by_role("button", name=re.compile(r"^(Submit|Complete RSVP|Confirm|Attend|RSVP and pay organizer directly)$", re.I)).first
        try:
            await submit_button.wait_for(state="visible", timeout=5000)

            textarea = page.locator("textarea").first
            if await textarea.is_visible():
                await textarea.fill("Yes")
                print(f"[{event['event_id']}] Filled registration question.")

            await submit_button.click()
            print(f"[{event['event_id']}] Clicked modal confirmation button.")
        except Exception:
            print(f"[{event['event_id']}] No confirmation modal appeared.")

        # 3. Verify the RSVP actually succeeded before closing the page
        confirmation = page.get_by_text(re.compile(r"(You're going|You're on the waitlist|Edit RSVP)", re.I)).first
        await confirmation.wait_for(state="visible", timeout=10000)
        print(f"[{event['event_id']}] Verified: Successfully registered!")

    except Exception as e:
        screenshot_path = f"debug_{event['event_id']}.png"
        await page.screenshot(path=screenshot_path, full_page=True)
        print(f"[{event['event_id']}] Registration failed or could not be verified: {e}")
        print(f"[{event['event_id']}] Saved debug screenshot to {screenshot_path}")
    finally:
        await page.close()

async def main():
    async with async_playwright() as p:
        # Launch persistent context to reuse your login session
        context = await p.chromium.launch_persistent_context(
            user_data_dir="./meetup_session",
            channel="chrome",  # Uses your real installed Chrome instead of bundled Chromium
            headless=False, # Set to False initially to log in manually
            ignore_default_args=["--enable-automation"],
            args=["--disable-blink-features=AutomationControlled"],
        )

        tasks = [process_event(context, event) for event in EVENTS]
        await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
