
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd 
import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd 
import time


from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time


import time
import pandas as pd
from datetime import datetime, date
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time
import pandas as pd
from datetime import datetime, date
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def spileksperten():
    options = Options()
    options.add_argument("--headless")  # Remove if you want to see the browser
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)

    tip_data = []

    # Mapping of abbreviated months (Danish/English)
    months = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04",
        "maj": "05", "jun": "06", "jul": "07", "aug": "08",
        "sep": "09", "okt": "10", "nov": "11", "dec": "12"
    }

    try:
        driver.get("https://www.spilxperten.com/tips/")
        time.sleep(5)  # give JS time to render

        tip_elements = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.bc-tips-tip--link"))
        )

        tips_info = []
        for elem in tip_elements:
            odds = elem.text.strip().replace("*", "")
            url = elem.get_attribute("href")
            tips_info.append((url, odds))

        for url, odds in tips_info:
            try:
                driver.get(url)

                pred_element = wait.until(
                    EC.presence_of_element_located((By.CLASS_NAME, "bc-tips-event__bet"))
                )
                prediction = pred_element.text.strip()

                team1_element = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "span.bc-tips-event__title__team1"))
                )
                team2_element = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "span.bc-tips-event__title__team2"))
                )
                match_name = f"{team1_element.text.strip()} - {team2_element.text.strip()}"

                # Match date
                date_element = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "span.bc-tips-event__time-date"))
                )
                raw_date = date_element.text.strip()  # e.g., "28. sep."
                try:
                    day, mon_abbr = raw_date.split(". ")
                    mon_abbr = mon_abbr.replace(".", "").lower()  # remove trailing dot
                    month_num = months.get(mon_abbr)
                    current_year = datetime.today().year
                    date_str = f"{current_year}-{month_num}-{day}"
                    match_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                except Exception as e:
                    print(f"Failed to parse date '{raw_date}': {e}")
                    match_date = None

                # Only include today's matches
                if match_date == date.today():
                    tip_data.append({
                        "Website": "SpilXperten",
                        "Match": match_name,
                        "Date": match_date.strftime("%Y-%m-%d"),
                        "Odds": odds,
                        "Prediction": prediction
                    })

            except Exception as e:
                print(f"Failed for link: {url} | Error: {e}")
                continue

    finally:
        driver.quit()

    df = pd.DataFrame(tip_data, columns=["Website", "Match", "Date", "Odds", "Prediction"])
    return df



import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def odds_ekspert():
    options = Options()
    options.add_argument("--headless")
    
    # --- New Fixes for OddsEkspert ---
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--ignore-ssl-errors")
    # This hides the "Automation" flag that some firewalls block
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    # Use a very specific, modern User-Agent
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://oddsekspert.dk/odds-tips/dagens-spiltips/")

    try:
        wait = WebDriverWait(driver, 20)

        # Extract kickoff datetime
        kickoff_span = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//p[contains(@class, 'fusion-title-heading') and contains(., 'Kick-off:')]/span")
            )
        )
        raw_kickoff = kickoff_span.text.strip()
        match_datetime = datetime.strptime(raw_kickoff, "%Y-%m-%d %H:%M:%S")

        # Extract other info
        def get_text(label):
            p_element = wait.until(
                EC.presence_of_element_located((
                    By.XPATH,
                    f"//p[contains(@class, 'fusion-title-heading') and contains(., '{label}')]"
                ))
            )
            return p_element.find_element(By.TAG_NAME, "span").text

        match_text = get_text("Kamp:")
        tip_text = get_text("Spiltips:")
        odds_text = get_text("Odds:")

    except Exception as e:
        print("Error extracting info:", e)
        match_datetime, match_text, tip_text, odds_text = None, None, None, None

    finally:
        driver.quit()

    # Only include matches for today
    data = []
    if match_datetime and match_datetime.date() == datetime.today().date():
        data.append({
            "Website": "OddsEkspert",
            "Match": match_text,
            "Date": match_datetime.strftime("%Y-%m-%d %H:%M"),
            "Odds": odds_text,
            "Prediction": tip_text
        })

    return pd.DataFrame(data, columns=["Website", "Match", "Date", "Odds", "Prediction"])


def protipster():
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from bs4 import BeautifulSoup
    from webdriver_manager.chrome import ChromeDriverManager
    import pandas as pd
    import time

    options = Options()
    options.add_argument("--disable-gpu")
    options.add_argument("--headless")
    options.add_argument("--ignore-certificate-errors")  
    options.add_argument("--ignore-ssl-errors")        
    options.add_argument("--disable-web-security")      
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    try:
        driver.get("https://www.protipster.com/betting-tips/today")

        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "span.details-pick__match-data__teams"))
        )
        time.sleep(3)  # allow JS to fully render

        soup = BeautifulSoup(driver.page_source, "html.parser")
        tip_elements = soup.find_all("div", class_="details-pick")

        protipster_data = []
        today_str = date.today().strftime("%Y-%m-%d")
        for tip in tip_elements:
            try:
                match_el = tip.find("span", class_="details-pick__match-data__teams")
                prediction_el = tip.find("span", class_="details-pick__match-data__outcome")
                odds_el = tip.find("div", class_="details-pick__odds")

                match = match_el.get_text(strip=True).replace("VS", "-") if match_el else None
                prediction = prediction_el.get_text(strip=True) if prediction_el else None
                odds = odds_el.contents[0].strip() if odds_el else "-"  # get only the text, ignore nested div

                if match and prediction:
                    protipster_data.append({
                        "Website": "ProTipster",
                        "Match": match,
                        "Date": today_str,
                        "Odds": odds,
                        "Prediction": prediction
                    })
            except Exception as e:
                print(f"Error parsing tip: {e}")

    finally:
        driver.quit()

    if protipster_data:
        df_protipster = pd.DataFrame(protipster_data, columns=["Website", "Match","Date", "Odds", "Prediction"])
    else:
        df_protipster = pd.DataFrame(columns=["Website", "Match","Date", "Odds", "Prediction"])

    return df_protipster

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, date

def spilfiduser():
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-gpu")
    options.add_argument("--ignore-certificate-errors")  
    options.add_argument("--ignore-ssl-errors")         
    options.add_argument("--disable-web-security")      
    options.add_argument("--no-sandbox")
    options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)

    all_data = []

    danish_months = {
        "januar": "January",
        "februar": "February",
        "marts": "March",
        "april": "April",
        "maj": "May",
        "juni": "June",
        "juli": "July",
        "august": "August",
        "september": "September",
        "oktober": "October",
        "november": "November",
        "december": "December"
    }

    try:
        url = "https://spilfiduser.dk"
        driver.get(url)
        buttons = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.btc-cta")))

        for i in range(len(buttons)):
            buttons = driver.find_elements(By.CSS_SELECTOR, "span.btc-cta")
            button = buttons[i]
            driver.execute_script("arguments[0].scrollIntoView(true);", button)
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", button)
            time.sleep(1)

            try:
                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".btc-container")))
                time.sleep(1)
                container = driver.find_element(By.CSS_SELECTOR, ".btc-container")
                boxes = container.find_elements(By.CSS_SELECTOR, ".btc-box")

                for box in boxes:
                    try:
                        table = box.find_element(By.CSS_SELECTOR, "table.btc-tip-info-table")
                        rows = table.find_elements(By.TAG_NAME, "tr")
                        betting_info = {}
                        for row in rows:
                            cells = row.find_elements(By.TAG_NAME, "td")
                            if len(cells) == 2:
                                key = cells[0].text.strip().replace(":", "")
                                value = cells[1].text.strip()
                                betting_info[key] = value

                        # Parse "Spilstop" date
                        match_date = None
                        raw_date = betting_info.get("Spilstop")
                        if raw_date:
                            try:
                                # Remove weekday
                                _, rest = raw_date.split(" ", 1)  # e.g., "29. september 2025, 18:45"
                                # Replace Danish month with English
                                for da, en in danish_months.items():
                                    rest = rest.replace(da, en)
                                # Parse date
                                match_date = datetime.strptime(rest, "%d. %B %Y, %H:%M").date()
                            except:
                                match_date = None

                        # Only include today's matches
                        if match_date == date.today():
                            all_data.append({
                                "Website": "SpilFiduser",
                                "Match": betting_info.get("Begivenhed"),
                                "Date": match_date.strftime("%Y-%m-%d"),
                                "Odds": betting_info.get("Odds"),
                                "Prediction": betting_info.get("Udfald")
                            })

                    except Exception as e:
                        print("⚠️ Error scraping box:", e)

            except:
                continue

            driver.back()
            wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.btc-cta")))
            time.sleep(0.5)

    finally:
        driver.quit()

    return pd.DataFrame(all_data, columns=["Website", "Match", "Date", "Odds", "Prediction"])


def setting_odds(df):
    match_counts = df['Match'].value_counts()
    df['Frequency'] = df['Match'].map(match_counts)
    df_sorted = df.sort_values(by='Frequency', ascending=False).reset_index(drop=True)
    return df_sorted



def main():
    print("🚀 Starting the Master Scraper...")
    
    # Define the scrapers and their functions
    scrapers = [
        ("Spileksperten", spileksperten),
        ("Protipster", protipster),
        ("Spilfiduser", spilfiduser)
    ]
    
    list_of_dfs = []

    for name, scraper_func in scrapers:
        print(f"\n--- 📡 Processing: {name} ---")
        try:
            # Attempt to run the specific scraper
            df = scraper_func()
            
            if df is not None and not df.empty:
                # Remove duplicates for this specific site
                df = df.drop_duplicates(subset=["Match", "Prediction", "Odds"])
                list_of_dfs.append(df)
                print(f"✅ {name}: Found {len(df)} matches.")
            else:
                print(f"⚠️ {name}: Ran successfully but returned no data (possibly no matches for today).")
                
        except Exception as e:
            # This captures the error but allows the loop to continue
            print(f"❌ {name} FAILED with error: {e}")

    # --- 3️⃣ Combine all successful sites ---
    if not list_of_dfs:
        print("\n💀 CRITICAL: All scrapers failed or returned no data. Nothing to process.")
        return

    print("\n📊 Combining results from successful scrapers...")
    df_combined = pd.concat(list_of_dfs, ignore_index=True)

    # --- 4️⃣ Aggregate tips per match per site ---
    df_aggregated = df_combined.groupby(['Website', 'Match']).agg({
        'Odds': lambda x: ', '.join([str(o) for o in x if o and o != 'Læs tippet']),
        'Prediction': lambda x: ', '.join([str(p) for p in x if p]),
        'Date': 'first' # Keep the date
    }).reset_index()

    # --- 5️⃣ Compute Frequency ---
    df_aggregated['Frequency'] = df_aggregated.groupby('Match')['Match'].transform('count')

    # --- 6️⃣ Final Sort ---
    df_final = df_aggregated.sort_values(by=['Frequency', 'Website'], ascending=[False, True]).reset_index(drop=True)
    df_final['Odds'] = df_final['Odds'].replace('', '-')

    # --- 7️⃣ Result ---
    print("\n--- ✅ FINAL TABLE ---")
    print(df_final.to_string()) # Printing as string so it's readable in terminal
    
    # If you still want the HTML for emails:
    # html_table = df_final.to_html(index=False, escape=False)



if __name__ == "__main__":
    main()