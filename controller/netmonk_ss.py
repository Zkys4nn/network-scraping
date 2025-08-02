import os
import time
import shutil
import re
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()
login_url = os.getenv('netmonk_login')
scrape_url = os.getenv('netmonk_ss')

options = Options()
options.add_argument('--headless')
options.add_argument('--log-level=2')
options.add_argument("--window-size=2560,1440")
options.add_argument('--force-device-scale-factor=0.8')
options.add_argument('--ignore-certificate-errors')
options.add_argument('--allow-insecure-localhost')

driver = webdriver.Chrome(options=options)

def sanitize_filename(name):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name)

def netmonk_ss(start_date_str, end_date_str, auth_cookie, profile_cookie):
    print(start_date_str)
    print(end_date_str)
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    start_label = f"Choose {start_date.strftime('%A')}, {start_date.day} {start_date.strftime('%B %Y')}"
    end_label = f"Choose {end_date.strftime('%A')}, {end_date.day} {end_date.strftime('%B %Y')}"

    start_month = str(start_date.strftime('%B'))
    end_month = str(end_date.strftime('%B'))

    start_year = str(start_date.strftime('%Y'))
    end_year = str(start_date.strftime('%Y'))

    head = f"{start_month}_{start_year}_to_{end_month}_{end_year}"

    try:
        driver.get(login_url)
        driver.add_cookie({
            'name': 'HSI_FEW_MONITORING_auth',
            'value': auth_cookie
        })
        driver.add_cookie({
            'name': 'HSI_FEW_MONITORING_profile',
            'value': profile_cookie
        })
                
        driver.get(scrape_url)
        print('Set cookies success')
        
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "sc-ezbkAF")))

        all_data = []
        for loop in range(1):
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "sc-ezbkAF")))

            time.sleep(1)
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            rows = soup.find('div', class_='sc-efQSVx bVwIim rdt_TableBody')
            row_elements = rows.find_all('div', class_='sc-ezbkAF hSSKMz rdt_TableRow')

            for idx, row in enumerate(row_elements, start=1):
                try:
                    cells = row.find_all('div', class_='sc-fKVqWL sc-bBHxTw sc-iwjdpV eqHelO bZIcKG jFNWxx rdt_TableCell')
                    if len(cells) >= 2:
                        device_name = sanitize_filename(cells[1].get_text(strip=True)) 
                    else:
                        continue

                    time.sleep(0.5)
                    button_xpath = f"(//div[@class='sc-efQSVx bVwIim rdt_TableBody']//button[@type='button'])[{idx}]"
                    element = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, button_xpath)))
                    time.sleep(0.5)

                    if element.get_attribute("disabled"):
                        all_data.append({'inet': device_name, 'status': 'dilewatkan'})
                        print('button di skip')
                        continue
                    time.sleep(0.5)
                    element.click()
                    time.sleep(2)

                    source2 = driver.page_source
                    soup2 = BeautifulSoup(source2, 'html.parser')
                    time.sleep(0.5)
                    try:
                        device_name_element = soup2.find('h1', class_=re.compile(r'block.*text-xl.*font-bold'))
                        if device_name_element:
                            device_name = sanitize_filename(device_name_element.get_text(strip=True)) 
                        else:
                            continue
                    except:
                        print('dt name gk ada')

                    button_awal = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.sc-gsTEea.eFaztT")))
                    button_awal.click()

                    button_prev = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "button.react-datepicker__navigation--previous"))
                    )

                    while True:
                        current_month = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.react-datepicker__current-month")))
                        if start_month in current_month.text:
                            break
                        button_prev.click()
                        time.sleep(0.2)

                    tanggal_awal = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, f"//div[@aria-label='{start_label}']"))
                    )
                    tanggal_awal.click()
                    time.sleep(0.2)
                    
                    if end_month != start_month:
                        button_next = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.react-datepicker__navigation--next"))
                        )

                        while True:
                            current_month = WebDriverWait(driver, 10).until(
                                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.react-datepicker__current-month"))
                            )
                            if any(end_month in month.text for month in current_month):
                                break
                            
                            button_next.click()
                            time.sleep(0.2)

                    tanggal_akhir = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, f"//div[@aria-label='{end_label}']"))
                    )
                    tanggal_akhir.click()
                    time.sleep(0.2)


                    button_apply = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, '//button[span[text()="Apply"]]')))
                    button_apply.click()
                    time.sleep(0.75)
                    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, '//div[@class="flex flex-row gap-2 items-center"]')))
                    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, '//span[@class="w-2 h-2 rounded-full" and @style="background-color: rgb(46, 184, 126);"]')))
                    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, '//span[@class="font-semibold" and text()="Online"]')))

                    time.sleep(1)
                    element = driver.find_element(By.CSS_SELECTOR, 'main.main')
                    screenshot_dir = f"netmonk_screenshot/utility_screenshot_{head}"
                    os.makedirs(screenshot_dir, exist_ok=True)
                    element.screenshot(f"{screenshot_dir}/{device_name}.png")
                    print(f"Data ke-{idx} {loop+1} DT-NAME {device_name} berhasil diambil")
                    all_data.append({'inet': device_name, 'status': 'sukses'})

                    driver.get(scrape_url)
                    time.sleep(0.5)

                except Exception as e:
                    print(f"Error during data scraping: {e}")
                    driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.F5)
                    time.sleep(2)
                    WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'main.main')))
                    WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.XPATH, '//div[@class="flex flex-col gap-5"]')))
                    element = driver.find_element(By.CSS_SELECTOR, 'main.main')
                    screenshot_dir = f"netmonk_screenshot/utility_screenshot_{head}"
                    os.makedirs(screenshot_dir, exist_ok=True)
                    element.screenshot(f"{screenshot_dir}/{device_name}.png")
                    all_data.append({'inet': device_name, 'status': 'test'})
                    print("Error screenshot saved.")

                    driver.get(scrape_url)
                    time.sleep(0.5)

        df = pd.DataFrame(all_data)
        date = time.strftime("%Y-%m-%d")
        filename = f"STATUS_NETMONK_WEEK_{date}.xlsx"
        output_file = os.path.join(f"netmonk_screenshot/utility_screenshot_{head}", filename)
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df.to_excel(output_file, index=False)

        zip_filename = f"utility_screenshot_{start_label}_to_{end_label}" 
        output_zip = f"netmonk_screenshot/{zip_filename}.zip"
        
        if os.path.exists(screenshot_dir) and os.listdir(screenshot_dir):
            shutil.make_archive(output_zip.replace(".zip", ""), 'zip', screenshot_dir)
            print(f"ZIP file berhasil dibuat: {output_zip}")
        else:
            print(f"Folder {screenshot_dir} tidak ditemukan atau kosong.")
        time.sleep(3)

        return output_zip 
    
    finally:
        driver.delete_all_cookies()
        driver.quit()

# if __name__ == '__main__':
#     start_date_str = "2025-06-01"
#     end_date_str = "2025-06-04"
#     auth_cookie = 'U2FsdGVkX19GWq0tZ0ScBaD1A0olOiWxmQ0lFXDgqamPFvGGB1ALjGLQEb0jcWra%2FPUGVnmxR5mhnpxtiL2bsgGBkDgbfMV8gn4Thkd%2FyoMVyXTuCfnmPrRmjSRyNtKTiS%2BJLQPpOxl1bFWSVPAp9sdwiOlUc2NEsuwDixi6ZBbm8yA52z%2BNeKxRlO%2BVDWK651YgYBm8Pfcu7Ixu5sloan0XL5N9ytCxUHHFctYqXkINQ1WOEXTKc2UuBPcF%2BNnAw2h8AFArqGGL%2BtbKpxpCMSnHHeLhLpNfrHkNCeETt4Z6LHHIZwJXbmujtj660Ln8'
#     profile_cookie = 'U2FsdGVkX191%2BncnTR%2FLyuOmJUeTILq3HW4AxzXmM84RAHR9rn%2FnjiyJCHZWDPwcsqzw5LaMvBl91PEEg516v3ZrpMYdFB6N2TvuuWQpuhpprwkbtfBcuC0Ne6LNZ88FOSSAOAttp7MWD1%2BXdJsu2vi35MGLyspi0J9GgeLiKfkjS6xNcL0a%2BWuY5ABlTE%2F9LBLVICajZlERx1A5PSnDF0%2BZLNJU9%2BIvqXAKIFHDsnM%3D'
#     netmonk_ss(start_date_str, end_date_str, auth_cookie, profile_cookie)
