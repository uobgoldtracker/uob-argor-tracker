import json
import os
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

URL = "https://www.uobgroup.com/online-rates/gold-and-silver-prices.html"
DATA_FILE = "data.json"
SGT = timezone(timedelta(hours=8))

def scrape_argor_100gm():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto(URL, wait_until="networkidle", timeout=60000)
        
        # Wait for the dynamic price rows to render
        page.wait_for_selector("table tbody tr", timeout=30000)
        
        rows = page.query_selector_all("table tbody tr")
        timestamp = datetime.now(SGT).strftime("%Y-%m-%d %H:%M")
        target_entry = None

        for row in rows:
            cols = [c.inner_text().strip() for c in row.query_selector_all("td")]
            # Columns: [0] DESCRIPTION | [1] UNIT | [2] BANK SELLS (SGD) | [3] BANK BUYS (SGD)
            if len(cols) >= 4:
                desc = cols[0].lower()
                unit = cols[1].lower()
                
                if "argor" in desc and "cast" in desc and "100" in unit:
                    try:
                        sells = float(cols[2].replace(",", "").strip())
                        buys = float(cols[3].replace(",", "").strip())
                        target_entry = {
                            "timestamp": timestamp,
                            "description": cols[0],
                            "unit": cols[1],
                            "bank_sells": sells,
                            "bank_buys": buys
                        }
                        break
                    except ValueError:
                        continue

        browser.close()
        return target_entry

def update_data(entry):
    if not entry:
        print("Argor Cast Bar 100GM not found on page.")
        return

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
    else:
        history = []

    history.append(entry)

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)
    print(f"Saved: {entry}")

if __name__ == "__main__":
    result = scrape_argor_100gm()
    update_data(result)
