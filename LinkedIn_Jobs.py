# -*- coding: utf-8 -*-
"""
Created on Sun Mar 12 14:17:45 2023

@author: mprav
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.keys import Keys
from datetime import datetime
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import numpy as np
#from sodapy import Socrata
from openpyxl import load_workbook
from tqdm import tqdm
import os
import glob
import re
#from googlesearch import search
import time
import xmltodict
import copy
import json
from selenium.webdriver.chrome.service import Service



#driver = webdriver.Chrome(executable_path='C:/Users/mprav/Downloads/chromedriver-win64/chromedriver.exe')
service = Service(executable_path = 'C:/Users/mprav/Downloads/chromedriver-win64/chromedriver.exe')
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=service, options=options)

driver.get("https://www.linkedin.com/login")
time.sleep(2)
driver.fullscreen_window()

#print('Enter your Linkedin Credentials\n\n')
#print('Enter your Email ID:\t')
EMAIL_ID = 'm.praveentendulkar@hotmail.com'
#print('Enter your password:\t')
PASSWORD = 'tendulkar10' 

email_input = driver.find_element(By.XPATH, '//*[@id="username"]')
email_input.send_keys(EMAIL_ID)
pass_input = driver.find_element(By.XPATH, '//*[@id="password"]')
pass_input.send_keys(PASSWORD)

login_btn = driver.find_element(By.XPATH, '//*[@id="organic-div"]/form/div[4]/button')    #Linkedin Login
login_btn.click()

time.sleep(5)

#driver.get('https://www.linkedin.com/jobs/')


################   Link for job search with all the required filters
#driver.get('https://www.linkedin.com/jobs/search/?currentJobId=3515279866&f_AL=true&f_JT=P%2CC%2CT&f_TPR=r604800&geoId=103644278&keywords=data%20scientist&location=United%20States&refresh=true')

driver.get('https://www.linkedin.com/jobs/search/?currentJobId=3792262001&f_AL=true&f_E=2%2C3%2C4&f_TPR=r604800&geoId=90000064&keywords=Data%20Scientist&location=Austin%2C%20Texas%20Metropolitan%20Area&origin=JOB_SEARCH_PAGE_JOB_FILTER&refresh=true')

time.sleep(5)

pages = driver.find_elements_by_css_selector("[class*=artdeco-pagination]")

page_count = 9

for page in range(page_count):
    try:
        pages = driver.find_elements_by_css_selector("[class*=artdeco-pagination]")
        pages[page+2].click()
    except:
        try:
            while True:
                driver.find_element(By.XPATH, '/html/body/div[1]/section/div/div[1]/button').click()
                time.sleep(0.5)
        except:
            pages = driver.find_elements_by_css_selector("[class*=artdeco-pagination]")
            pages[page+2].click()
    time.sleep(4)
    job_list = driver.find_elements_by_css_selector("[class*=jobs-search-results__list-item]")

    for job in job_list:
        print('\n')
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'start', inline: 'center'});", job)
        time.sleep(2)
        job.click()
        time.sleep(4)
        try:
            #############                Click Easy Apply
            opens = False
            driver.find_element(By.XPATH, '/html/body/div[5]/div[3]/div[4]/div/div/main/div/div[2]/div/div[2]/div/div[1]/div/div[1]/div/div[1]/div[1]/div[4]/div/div/div/button').click()
            time.sleep(0.3)
            opens = True
            
            
            
            
            #############                Details Page
            try:
                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/form/footer/div[2]/button').click()
                time.sleep(0.3)
            except:
                #############           if submit is in first page
                try:
                    try:
                        driver.find_element(By.CLASS_NAME, 'job-details-easy-apply-footer__section').click()
                        time.sleep(0.3)
                    except:
                        time.sleep(0.3)
                    try:
                        driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div/form/footer/div[3]/button').click()
                        print('Submitted')
                        time.sleep(4)
                    except:
                        driver.find_element(By.XPATH, '/html/body/div[3]/div/div/button').click()
                        time.sleep(0.3)
                        driver.find_element(By.XPATH, '/html/body/div[3]/div[2]/div/div[3]/button[2]').click()
                        time.sleep(0.3)
                        print('Saved')
                    
                except:
                    time.sleep(0.3)
            
            
            
                    
            #############                Resume Page
            try:
                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/form/div/div/div/div[1]/div/div/div[1]/div[2]/button[1]').click()
                time.sleep(0.3)
                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/form/footer/div[2]/button[2]').click()
                time.sleep(0.3)
            except:
                time.sleep(0.3)
            
            
            
            
            #############                Additional Questions Page
            try:
                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/form/footer/div[2]/button[2]').click()
                time.sleep(1)
                if len(driver.find_elements_by_class_name('job-details-easy-apply-footer__section')) == 0:
                    raise Exception()
                '''
                elements = driver.find_elements(By.XPATH, f"//*[contains(@id, '{'text-entity-list-form'}')]")
                ids = [element.get_attribute("id") for element in elements]
                '''
            
            except:
                #############                if Work Authorization Page exists
                try:
                    driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/form/footer/div[2]/button[2]').click()
                    time.sleep(1)
                    if len(driver.find_elements_by_class_name('job-details-easy-apply-footer__section')) == 0:
                        raise Exception()
                    '''
                    elements = driver.find_elements(By.XPATH, f"//*[contains(@id, '{'text-entity-list-form'}')]")
                    ids = [element.get_attribute("id") for element in elements]
                    '''
                
                except:
                    #############                if submit comes directly after Resume
                    try:
                        try:
                            driver.find_element(By.CLASS_NAME, 'job-details-easy-apply-footer__section').click()
                            time.sleep(0.5)
                        except:
                            time.sleep(0.3)
                        try:
                            driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/div/footer/div[3]/button[2]').click()
                            time.sleep(4)
                        except:
                            try:
                                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/div/footer/div[2]/button[2]').click()
                                time.sleep(4)
                            except:
                                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/button').click()
                                time.sleep(0.3)
                                driver.find_element(By.XPATH, '/html/body/div[3]/div[2]/div/div[3]/button[2]').click()
                                time.sleep(0.3)
                                time.sleep(0.3)
                                print('Saved')
                    except:
                        time.sleep(0.3)
                    
            
            
            
            
            #############                Submit Application Page
            try:
                driver.find_element(By.CLASS_NAME, 'job-details-easy-apply-footer__section').click()
                time.sleep(0.5)
            except:
                time.sleep(0.3)
            try:
                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/div/footer/div[3]/button[2]').click()
                time.sleep(4)
                print('Submitted')
            except:
                try:
                    driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/div[2]/div/footer/div[2]/button[2]').click()
                    time.sleep(4)
                    print('Submitted')
                except:
                    time.sleep(0.3)
                
            
            #############                Confirmation Page
            try:
                driver.find_element(By.XPATH, '/html/body/div[3]/div/div/button').click()
                time.sleep(0.3)
            except:
                time.sleep(0.3)
            
        except:
            time.sleep(2)
            if ~opens:
                print('Already Applied')
        
        
        




'''
job_box = driver.find_elements(By.CLASS_NAME, 'ember-view   jobs-search-results__list-item occludable-update p0 relative scaffold-layout__list-item')

job_box = driver.find_element(By.XPATH, '//*[@id="global-nav-search"]')
job_box.click()
time.sleep(1)
job_input = driver.find_element(By.XPATH, '//*[@id="jobs-search-box-keyword-id-ember24"]')
job_input.send_keys('Data Analyst')
time.sleep(0.1)
loc_input = driver.find_element(By.XPATH, '//*[@id="location-typeahead-instance-ember24"]/div/input[2]')
job_input.send_keys('United States')
time.sleep(0.1)
input.send_keys(Keys.ENTER)
'''

