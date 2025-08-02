from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import os
from dotenv import load_dotenv
from PIL import Image
import pytesseract
import re
import pandas as pd
from datetime import datetime
from controller.convert.convert_kbps import convert_to_k
import shutil

def cacti_scraper(start_date_str, end_date_str):
    load_dotenv()
    
    username = os.getenv('unamecacti')
    password = os.getenv('passwordcacti')
    login_url = os.getenv('cacti_login')
    scrape_url = os.getenv('cacti_scrape')
    options = Options()

    options.add_argument("--headless")
    options.add_argument("--window-size=2560,1440")
    options.add_argument('--force-device-scale-factor=1.0')
    options.add_argument('--log-level=2')
    driver = webdriver.Chrome(options=options)

    first_time = "09:00"
    end_time = "17:00"

    try:
        start_date = datetime.strptime(f"{start_date_str} {first_time}", "%Y-%m-%d %H:%M")
        end_date = datetime.strptime(f"{end_date_str} {end_time}", "%Y-%m-%d %H:%M")
        print("Start Date:", start_date)
        print("End Date:", end_date)
    except ValueError as e:
        print("Error parsing date/time:", e)

    print(start_date_str)

    data = ['tbranch-255_anchor', 'tbranch-296_anchor', 'tbranch-515_anchor', 'tbranch-366_anchor', 'tbranch-272_anchor', 'tbranch-445_anchor', 'tbranch-284_anchor', 'tbranch-360_anchor', 'tbranch-498_anchor', 'tbranch-540_anchor', 'tbranch-261_anchor', 'tbranch-395_anchor', 'tbranch-428_anchor', 'tbranch-311_anchor', 'tbranch-574_anchor', 'tbranch-557_anchor', 'tbranch-19_anchor', 'tbranch-312_anchor', 'tbranch-278_anchor', 'tbranch-394_anchor', 'tbranch-456_anchor', 'tbranch-487_anchor']
    graph = ['447', '549', '676', '587', '482', '619', '515', '579', '668', '692', '461', '603', '611', '565', '708', '700', '73', '570', '497', '595', '653', '661']
    
    try:
        driver.get(login_url)

        WebDriverWait(driver, 20).until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'loginCenter')))

        driver.find_element(By.XPATH, "//input[@name='login_username']").send_keys(username)
        time.sleep(0.5)
        driver.find_element(By.XPATH, "//input[@name='login_password']").send_keys(password)
        time.sleep(0.5)
        driver.find_element(By.XPATH, "//input[@role='button']").click()
        time.sleep(1)

        print(len(data))

        all_data = []
        for i in range(len(data)):
            try:
                driver.get(scrape_url)
                time.sleep(1)

                driver.find_element(By.XPATH, "//i[@class='jstree-icon jstree-ocl']").click()
                time.sleep(1)

                WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//input[@id='date1']")))

                date_input_1 = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//input[@id='date1']")))
                new_date_1 = f"{start_date}"
                driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));", date_input_1, new_date_1)
                time.sleep(0.5)

                date_input_2 = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//input[@id='date2']")))
                new_date_2 = f"{end_date}"
                driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));", date_input_2, new_date_2)
                time.sleep(0.5)

                driver.find_element(By.XPATH, "//input[@id='tsrefresh']").click()
                time.sleep(0.5)
                
                driver.find_element(By.XPATH, f"//a[@id='{data[i]}']").click()
                dt_name = driver.find_element(By.XPATH, f"//a[@id='{data[i]}']").text
                element = WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.XPATH, f"//img[@graph_id='{graph[i]}']")))
                WebDriverWait(driver, 20).until(lambda d: d.execute_script("return arguments[0].complete && arguments[0].naturalWidth > 0 && arguments[0].naturalHeight > 0", element))
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
                print(data[i], dt_name)
               
                try :
                    actions = ActionChains(driver)
                    actions.context_click(element).perform()
                    time.sleep(0.5)

                    span_graph = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space(text())='Graph']")))
                    span_graph.click()
                    time.sleep(0.5)

                    driver.find_element(By.XPATH, "//span[@class='zoomContextMenuAction__newTab']").click()
                    driver.switch_to.window(driver.window_handles[-1])

                    svg_elem = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "svg")))

                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", svg_elem)
                    driver.execute_script("""
                        arguments[0].setAttribute('width', arguments[0].width.baseVal.value * 2.4);
                        arguments[0].setAttribute('height', arguments[0].height.baseVal.value * 2.4);
                        """, svg_elem)

                    time.sleep(1)

                    screenshot_dir = "output/cacti/ss"
                    os.makedirs(screenshot_dir, exist_ok=True)
                    screenshot_path = os.path.join(screenshot_dir, f"{dt_name}.png")
                    svg_elem.screenshot(screenshot_path)

                    screenshot_dir = "output/cacti/ss"
                    os.makedirs(screenshot_dir, exist_ok=True)
                    time.sleep(1)

                    img_path = f"output/cacti/ss/{dt_name}.png"
                    img = Image.open(img_path)
                    width, height = img.size
                    crop_bottom = 100
                    crop_height = height - crop_bottom

                    cropped_img = img.crop((700, 850, 1450, crop_height))
                    cropped_img_path = f"{img_path}_crop.png"
                    cropped_img.save(cropped_img_path)
                                            
                    if len(driver.window_handles) > 1:
                        driver.close()
                        driver.switch_to.window(driver.window_handles[0])
                        time.sleep(1)

                except Exception as e:
                    print('error di halaman image')

            except Exception as e:
                print(f'Error processing {data[i]}: {e}')

            try:
                pytesseract.pytesseract.tesseract_cmd = r'YOUR PATH OF TESSERACT'

                image_path = cropped_img_path

                if os.path.exists(image_path):
                    try:
                        img = Image.open(image_path)
                        time.sleep(1)
                        text = pytesseract.image_to_string(img)
                        time.sleep(0.5)
                        average_match = re.search(r'Average:\s([\d.]+\s[M])', text) or re.search(r'Average:\s([\d.]+\s[k])', text)
                        time.sleep(1)
                        if average_match:
                            average_value = average_match.group(1)
                            convert_avg = convert_to_k(average_value)
                            all_data.append({'Nama DT': dt_name, 'Average': convert_avg})
                        else:
                            all_data.append({'Nama DT': dt_name, 'Average': 0})
                    except:
                        all_data.append({'Nama DT': dt_name, 'Average': 'error processing image'})
                else:
                    all_data.append({'Nama DT': dt_name, 'Average': 'image tidak ada'})
            except:
                continue

            try:
                for i in range(len(data)):
                    shutil.rmtree("output/cacti/ss", ignore_errors=True)
            except:
                continue

        time.sleep(1)
        df = pd.DataFrame(all_data)
        filename = f"DATA_CACTI_{start_date_str}-to-{end_date_str}.xlsx"
        output_file = os.path.join("output/cacti", filename)
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df.to_excel(output_file, index=False)

        return output_file

    finally:
        driver.delete_all_cookies()
