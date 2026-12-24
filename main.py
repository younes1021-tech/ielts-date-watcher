
import os
import requests
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

URL = "https://ieltsregistration.britishcouncil.org/?country=dz&examType=ac"

def notify(message):
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": message},
        timeout=20
    ).raise_for_status()

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        response = page.goto(
            URL,
            wait_until="domcontentloaded",
            timeout=90000
        )

        page.wait_for_timeout(10000)

        status = response.status if response else "No response"
        title = page.title()
        final_url = page.url
        body = page.locator("body").inner_text()[:3000]

        print("HTTP STATUS:", status)
        print("PAGE TITLE:", title)
        print("FINAL URL:", final_url)
        print("PAGE CONTENT:", body)

        browser.close()

        if status == 200 and "Access Denied" not in body:
            result = "Portal responded without an Access Denied page."
        else:
            result = "Portal access is still blocked or unsuccessful."

        notify(
            "IELTS portal diagnostic:\n"
            f"HTTP status: {status}\n"
            f"Title: {title}\n"
            f"Result: {result}"
        )

if __name__ == "__main__":
    main()


