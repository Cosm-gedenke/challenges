from playwright.sync_api import sync_playwright
import os

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:1337")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or "URUR"

def set_admin_bot_join_room(username):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--single-process",
            "--disable-extensions",
            "--disable-background-networking",
            "--disable-sync",
            "--disable-default-apps",
            "--disable-translate",
            "--no-first-run",
            "--disable-features=TranslateUI",
            "--js-flags=--max-old-space-size=512",
        ])
        page = browser.new_page()
        try:
            page.goto(f"{BASE_URL}/login")
            page.fill('input[name="username"]', "admin")
            page.fill('input[name="password"]', ADMIN_PASSWORD)
            page.click('button[type="submit"]')
            page.goto(f"{BASE_URL}/converse?username={username}")
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(100_000)
        finally:
            browser.close()
