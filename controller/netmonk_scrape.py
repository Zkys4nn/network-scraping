from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import os
import time
from controller.convert.convert_kbps import convert_to_kbps

def netmonk_scrape(start_date_str, end_date_str, auth_cookie, profile_cookie):
    load_dotenv()
    login_url = os.getenv('netmonk_login')
    scrape_url = os.getenv('netmonk_scrape')

    time.sleep(3)

    options = Options()
    options.add_argument('--headless')
    options.add_argument('--log-level=2')
    options.add_argument("--window-size=2560,1440")
    options.add_argument('--force-device-scale-factor=0.8')
    driver = webdriver.Chrome(options=options)


    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    start_label = f"Choose {start_date.strftime('%A')}, {start_date.day} {start_date.strftime('%B %Y')}"
    end_label = f"Choose {end_date.strftime('%A')}, {end_date.day} {end_date.strftime('%B %Y')}"

    start_month = start_date.strftime('%B %Y')
    end_month = end_date.strftime('%B %Y')

    start_file_date = start_date.strftime('%d %B %Y')
    end_file_date = end_date.strftime('%d %B %Y')

    print(start_month)
    print(end_month)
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
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "sc-ezbkAF")))
        print('Set cookies success')

        source = driver.page_source
        soup = BeautifulSoup(source, 'html.parser')

        data_list = []
        rows = soup.find('div', class_='sc-efQSVx bVwIim rdt_TableBody')
        if not rows:
            print("No rows found on the page.")
            return

        row_elements = rows.find_all('div', class_='sc-ezbkAF hSSKMz rdt_TableRow')
        for idx, row in enumerate(row_elements, start=1):
            cells = row.find_all('div', class_='sc-fKVqWL sc-bBHxTw sc-iwjdpV eqHelO bZIcKG jFNWxx rdt_TableCell')
            if len(cells) >= 2:
                inet_num = cells[0].get_text(strip=True)
                device_name = cells[1].get_text(strip=True)

                try:
                    button_xpath = f"(//div[@class='sc-efQSVx bVwIim rdt_TableBody']//button[@type='button'])[{idx}]"
                    element = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, button_xpath))
                    )

                    if element.get_attribute("disabled"):
                        print(f"data ke-{idx} dilewatkan, value set : 0")
                        data_list.append({'inet': inet_num, 'device_name': device_name, 'index': idx, 'raw_value': 'Button skipped', 'value': 0})
                        continue

                    element.click()
                    time.sleep(2.5)

                    button_awal = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.sc-gsTEea.eFaztT")))
                    button_awal.click()
                    time.sleep(0.2)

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

                    button_apply = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, '//button[span[text()="Apply"]]'))
                    )
                    button_apply.click()
                    time.sleep(1)

                    source = driver.page_source
                    soup = BeautifulSoup(source, 'html.parser')
                    test = soup.find_all('div', class_='flex-1 flex flex-col justify-center p-4 border border-gunmetal-30 rounded-md')

                    value = None
                    if test:
                        for div in test:

                            # ganti max
                            paragraph = div.find('p', class_='font-bold my-4 text-3xl text-gunmetal-100')
                            if paragraph:
                                value = paragraph.get_text(strip=True).replace(",", ".")
                    else:
                        print("Target div not found.")

                    converted_value = convert_to_kbps(value)
                    data_list.append({'inet': inet_num, 'device_name': device_name, 'index': idx, 'raw_value': value, 'value': converted_value})
                    print(f"Data ke-{idx} berhasil diambil")

                    driver.get(scrape_url)
                    time.sleep(2)
                    
                except Exception as e:
                    print(f'error index {idx}')
                    driver.back()
                    data_list.append({'inet': inet_num, 'device_name': device_name, 'index': idx, 'raw_value': 'Data terlewat', 'value': 'Data terlewat'})
                    time.sleep(2)

        df = pd.DataFrame(data_list)
        filename = f"NETMONK_{start_file_date}_to_{end_file_date}.xlsx"
        # filename = f"DATA_NETMONK_WEEK_{date.isocalendar()[1]-1}.xlsx"
        output_file = os.path.join("output/netmonk", filename)
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df.to_excel(output_file, index=False)
        print(f"Data saved to {output_file}")

        return output_file

    finally:

        driver.delete_all_cookies()
