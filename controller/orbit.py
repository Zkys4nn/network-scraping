from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import pandas as pd
import datetime
import os
from dotenv import load_dotenv

def orbit_scraper():
    load_dotenv()
    
    username = os.getenv('uname')
    password = os.getenv('password')
    login_url = os.getenv('orbit_login')
    scrape_url = os.getenv('orbit_scrape')

    options = Options()
    # options.add_argument("--headless")
    options.add_argument('--log-level=2')
    driver = webdriver.Edge(options=options)

    try:
        driver.get(login_url)
        print('login ini')
        time.sleep(5)
        driver.find_element(By.CLASS_NAME, "input").send_keys(username)
        print('masukin username berhasil')
        driver.find_element(By.CLASS_NAME, "input").send_keys(Keys.ENTER)
        print('click enter username berhasil')
        time.sleep(5)
        driver.find_element(By.CLASS_NAME, "input").send_keys(password)
        print('masukin password berhasil')
        driver.find_element(By.CLASS_NAME, "input").send_keys(Keys.ENTER)
        print('click enter password berhasil')
        time.sleep(1)

        # driver.find_element(By.XPATH, '//input[@data-testid="input"]').send_keys(username)
        # time.sleep(10)
        # driver.find_element(By.XPATH, '//input[@class="fix-container-text"]').send_keys(Keys.ENTER)
        # time.sleep(10)
        # driver.find_element(By.XPATH, '//input[@data-testid="input"]').send_keys(password)
        # time.sleep(10)
        # driver.find_element(By.XPATH, '//input[@class="fix-container-text"]').send_keys(Keys.ENTER)
        # time.sleep(10)
        

        # driver.get(scrape_url)
        time.sleep(15)

        all_data = [] 
        for page in range(10):
            response = driver.page_source
            soup = BeautifulSoup(response, 'html.parser')
            time.sleep(2)

            for data in soup.find_all('div', style=lambda x: x and 'flex-direction: row' in x):
                try:
                    wifi_name = data.find('p', style=lambda x: x and 'font-size: 18px' in x).get_text(strip=True)
                    modem_num = data.find_all('p', style=lambda x: x and 'font-size: 18px' in x)[1].get_text(strip=True)
                    utility = data.find('p', style=lambda x: x and 'font-size: 16px' in x).get_text(strip=True)
                    modem_name = data.find('input')['placeholder']
                except:
                    continue
                
                def delete_after_sign(text, sign):
                    index = text.find(sign)
                    return text[:index + len(sign)] if index != -1 else text
                
                nu = delete_after_sign(utility, "/")
                new_utility = nu.rstrip(nu[-3:])
                totaldata = utility.split("/", 1)[1]

                # datatotal = utility.removeprefix(utility[:2])
                new_ID = modem_num.removeprefix(modem_num[:2])

                all_data.append({
                    'Nama Modem': modem_name,
                    'Nama WiFi': wifi_name,
                    'Nomor Modem': new_ID,
                    'Sisa Data': new_utility,
                    'Total Data': totaldata
                })

                # print(all_data)
            time.sleep(7)
            if page < 19:
                try:
                    driver.find_element(By.XPATH, "//p[text()='Next']").click()
                    time.sleep(5)
                except Exception:
                    break
    
        date = datetime.datetime.now()
        filename = f"DATA_ORBIT_{date.day:02d}-{date.strftime('%B')}-{date.year}.xlsx"
        output_dir = os.path.join("output", "orbit")
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, filename)
        df = pd.DataFrame(all_data)
        df.to_excel(output_file, index=False)
        return output_file

    finally:
        driver.quit()
