from selenium import webdriver
from selenium.webdriver.common.by import By
import time
from selenium.webdriver.chrome.service import Service

service = Service(executable_path = 'C:/Users/mprav/Downloads/chromedriver-win64/chromedriver.exe')
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=service, options=options)

driver.get('https://web.whatsapp.com')

n = input('Scan whatsapp barcode and enter 1\n')

if n==1:
    lst = driver.find_elements(By.CLASS_NAME, 'x10l6tqk.xh8yej3.x1g42fcv')
    for i in range(3):
        lst[i].click()
        time.sleep(0.2)
        driver.find_elements(By.CLASS_NAME, 'selectable-text.copyable-text.x15bjb6t.x1n2onr6')[-1].send_keys('hi')
        driver.find_element(By.XPATH, '//*[@id="main"]/footer/div[1]/div/span/div/div[2]/div[2]/button').click()
        
                                                                                                 
    