
import os
import re
import requests
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

BOOKING_URL = (
    "https://ieltsregistration.britishcouncil.org/"
    "?country=dz&examType=ac"
)

def telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": message
        },
        timeout=20
    )
    response.raise_for_status()

def main():
    print("Opening British Council IELTS portal...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        page = browser.new_page()
        page.goto(
            BOOKING_URL,
            wait_until="domcontentloaded",
            timeout=90000
        )

        page.wait_for_timeout(15000)

        title = page.title()
        body = page.locator("body").inner_text(timeout=20000)

        selects = page.locator("select").count()

        print("PAGE TITLE:", title)
        print("DROPDOWNS FOUND:", selects)
        print("PAGE CONTENT:")
        print(body[:10000])

        for i in range(selects):
            options = page.locator("select").nth(i).locator(
                "option"
            ).all_inner_texts()

            print(f"DROPDOWN {i + 1}:", options)

        browser.close()

    telegram(
        "IELTS monitor diagnostic completed.\n"
        "British Council portal was opened.\n"
        f"Page: {title}\n"
        f"Dropdowns found: {selects}\n"
        "Check your GitHub Actions logs for portal details."
    )

if __name__ == "__main__":
    main()

