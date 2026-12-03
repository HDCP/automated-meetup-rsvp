import asyncio
from datetime import datetime, timedelta
from playwright.async_api import async_playwright

# Configure your target events here
# day_of_week: 0=Monday, 1=Tuesday, 2=Wednesday, 3=Thursday, 4=Friday, 5=Saturday, 6=Sunday
EVENTS = [
    {
        "group": "meetup-com-coed2020football", # Meetup Group Name from site goes here
        "event_id": "316143071", # Meetup Event ID from URL goes here
        "day_of_week": 2,
        "hour": 21,
        "minute": 30
    }
]

def get_next_registration_time(target_day, target_hour, target_minute):
    now = datetime.now()
    days_ahead = target_day - now.weekday()
    if days_ahead < 0 or (days_ahead == 0 and (now.hour > target_hour or (now.hour == target_hour and now.minute >= target_minute))):
        days_ahead += 7
        
    target_time = now.replace(hour=target_hour, minute=target_minute, second=10, microsecond=0) + timedelta(days=days_ahead)
    return target_time

async def process_event(context, event):
    url = f"https://www.meetup.com/{event['group']}/events/{event['event_id']}/"
    page = await context.new_page()
    
    target_time = get_next_registration_time(event['day_of_week'], event['hour'], event['minute'])
    wait_seconds = (target_time - datetime.now()).total_seconds()
    
    if wait_seconds > 0:
        print(f"[{event['event_id']}] Waiting {wait_seconds:.0f} seconds until {target_time}...")
        await asyncio.sleep(wait_seconds)

    print(f"[{event['event_id']}] Navigating to event page...")
    await page.goto(url)
    
    try:
        # Click the 'Attend' or 'RSVP' button
        attend_button = page.get_by_role("button", name="Attend")
        await attend_button.click(timeout=15000)
        
        # Check if a questionnaire popup appears and answer 'Yes'
        try:
            textarea = page.locator("textarea")
            await textarea.wait_for(state="visible", timeout=5000)
            await textarea.fill("Yes")
            
            submit_button = page.get_by_role("button", name="Submit")
            await submit_button.click()
            print(f"[{event['event_id']}] Answered questions and submitted RSVP.")
        except Exception:
            print(f"[{event['event_id']}] No questions required or form bypassed.")

        print(f"[{event['event_id']}] Successfully registered!")
        
    except Exception as e:
        print(f"[{event['event_id']}] Registration failed: {e}")
    finally:
        await page.close()

async def main():
    async with async_playwright() as p:
        # Launch persistent context to reuse your login session
        context = await p.chromium.launch_persistent_context(
            user_data_dir="./meetup_session",
            headless=False # Set to False initially to log in manually
        )
        
        tasks = [process_event(context, event) for event in EVENTS]
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
