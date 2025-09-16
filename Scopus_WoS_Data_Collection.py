from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from collections import defaultdict
from datetime import datetime
import pandas as pd
import time
import json
import re
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

# Set up the WebDriver (Chrome). Change path accordingly
service = Service(executable_path = 'C:/Users/mprav/Downloads/chromedriver-win64/chromedriver.exe')
options = webdriver.ChromeOptions()
#options.add_argument("--headless")
options.add_argument("--disable-gpu")
driver = webdriver.Chrome(service=service, options=options)

# Path where you want to save the files
path = 'C:/Users/mprav/Downloads/'

# input details
'''
emp_ids = [1,2,3,4,5]
Scopus_ids = ['57209182418']#, '57201477120', '59210827900', '57211856188', '57957047900']
wos_ids = ['S-3087-2018']#, 'U-5973-2018', 'HJP-2169-2023', 'JTT-9146-2023', 'ADL-2604-2022']
'''
emp_data = pd.read_excel(path+'CSE-1_Research IDs.xlsx')
emp_ids = list(emp_data['EMP ID'])
emp_name = list(emp_data['FACULTY NAME'].str.strip())
designation = list(emp_data['DESIGNATION'].str.strip())
Scopus_ids = emp_data['SCOPUS ID'].apply(lambda x: str(int(x)) if pd.notna(x) and isinstance(x, (float)) else x)
wos_ids = list(emp_data['WEB OF SCIENCE ID'].str.strip())
cnt = 0

# Scopus data collection
Scopus_papers_list = pd.DataFrame({'Employee ID':[], 'Author Name':[], 'Scopus ID':[], 'Scopus Paper Count':[], 'Scopus Citations Count':[], 'Scopus Papers':[], 'Scopus Publications by Year':[], 'Scopus Citations by Year':[], 'Scopus h-index':[]})

for id in Scopus_ids:
    if id is None or id == 'No SCOPUS ID':
        Scopus_papers_list.loc[len(Scopus_papers_list)] = [emp_ids[cnt], emp_name[cnt], None, None, None, None, None, None, None]
    else:
        try:
            driver.get('https://www.scopus.com/authid/detail.uri?authorId='+str(id))
            
            l = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, 'ViewType-module__egPVa')))
            
            if id == Scopus_ids[0]:
                dropdowns = driver.find_elements(By.CLASS_NAME, 'Select-module__vDMww')
                
                select = Select(dropdowns[-1])
                select.select_by_index(len(select.options) - 1)
                
                l = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, 'ViewType-module__egPVa')))
            
            Scopus_papers = []
            
            Name = driver.find_element(By.XPATH, '//*[@id="scopus-author-profile-page-control-microui__general-information-content"]/h1').text
            
            for i in range(len(l)):
                match_20 = re.search(r'\b20\d{2}\b', l[i].text)
        
                if match_20:
                    year = match_20.group()
                else:
                    # Step 2: If not found, look for 19xx
                    match_19 = re.search(r'\b19\d{2}\b', l[i].text)
                    year = match_19.group() if match_19 else None
                    
                Scopus_papers.append(l[i].text.split('\n')[0]+' : '+l[i].text.split('\n')[1]+' ('+year+')')
            
            elements = driver.find_elements(By.CSS_SELECTOR, "path.highcharts-point")
    
            # Extract year & citations
            citations = []
            for el in elements:
                label = el.get_attribute("aria-label")
                if label:  # Example: "2024, 84. Citations."
                    parts = label.split(",")
                    year = int(parts[0].strip())
                    count = int(parts[1].split(".")[0].strip())
                    citations.append((year, count))
            
            for i in range(1,len(citations)):
                if citations[i][0] <= citations[i-1][0]:
                    publications = citations[:i]
                    citations = citations[i:]
                    break
            else:
                publications = citations
                citations = []
            
            docs_cites = driver.find_elements(By.CLASS_NAME, 'MetricSection-module__omEUT')
            Scopus_papers_count = int(docs_cites[1].text.split('\n')[0])
            Scopus_citations_count = int(docs_cites[0].text.split('\n')[0])
            Scopus_hIndex = int(docs_cites[2].text.split('\n')[0])
            
            while Scopus_papers_count-len(Scopus_papers) > 0:
                driver.find_element(By.XPATH, '//*[@id="documents-panel"]/div/div/div[1]/div[6]/div/nav/ul/li[6]/button').click()
                
                l = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, 'ViewType-module__egPVa')))
                
                for i in range(len(l)):
                    match_20 = re.search(r'\b20\d{2}\b', l[i].text)
            
                    if match_20:
                        year = match_20.group()
                    else:
                        # Step 2: If not found, look for 19xx
                        match_19 = re.search(r'\b19\d{2}\b', l[i].text)
                        year = match_19.group() if match_19 else None
                        
                    Scopus_papers.append(l[i].text.split('\n')[0]+' : '+l[i].text.split('\n')[1]+' ('+year+')')
                
            grouped = defaultdict(list)
            for item in Scopus_papers:
                prefix = item.split(":", 1)[0].strip()
                grouped[prefix].append(item)
            
            Scopus_papers_grouped = list(grouped.values())
            
            list_of_papers = json.dumps(Scopus_papers_grouped)
            list_of_publications = json.dumps(publications)
            list_of_citations = json.dumps(citations)
            
            Scopus_papers_list.loc[len(Scopus_papers_list)] = [emp_ids[cnt], Name, id, Scopus_papers_count, Scopus_citations_count, list_of_papers, list_of_publications, list_of_citations, Scopus_hIndex]
            print(f'Scopus data for emp id {emp_ids[cnt]} collected')
            
        except Exception as e:
            print(f'Error processing ID {id}: {e}')
            Scopus_papers_list.loc[len(Scopus_papers_list)] = [emp_ids[cnt], emp_name[cnt], None, None, None, None, None, None, None]
        
    cnt += 1
    
# WoS data collection
WoS_papers_list = pd.DataFrame({'WoS ID':[], 'Author Name':[], 'WoS Paper Count':[], 'WoS Papers':[], 'WoS Citations':[]})
cnt = 0 

for id in wos_ids:
    if id is None or id == 'No WoS ID':
        WoS_papers_list.loc[len(WoS_papers_list)] = [id, None, None, None, None]
    else:
        try:
            again = True
            tries = 0
            while again:
                driver.get('https://www.webofscience.com/wos/author/record/'+id)
                
                l = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, 'author-details-section')))
                
                driver.execute_script("window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });")
                time.sleep(0.5)
                driver.execute_script("window.scrollTo({ top: document.body.scrollHeight/3, behavior: 'smooth' });")
                time.sleep(1.5)
                l = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, 'data-section')))
                driver.execute_script("window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });")
                time.sleep(1)
                driver.execute_script("window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });")
                time.sleep(1)
                l = WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, 'data-section')))
                
                
                
                try:
                    if cnt == 0:
                        WebDriverWait(driver, 5).until(
                            EC.presence_of_element_located((By.XPATH, '//*[@id="onetrust-close-btn-container"]/button'))).click()
                except:
                    pass
                
                Wos_papers = []
                
                Name = driver.find_element(By.CLASS_NAME, 'wat-author-name').text
                
                total_citations_wos = driver.find_elements(By.CLASS_NAME, 'wat-author-metric')[4].text
                total_publications = int(driver.find_elements(By.CLASS_NAME, 'wat-author-metric')[1].text)
                
                for i in range(len(l)):
                    match_20 = re.search(r'\b20\d{2}\b', l[i].text)
            
                    if match_20:
                        year = match_20.group()
                    else:
                        # Step 2: If not found, look for 19xx
                        match_19 = re.search(r'\b19\d{2}\b', l[i].text)
                        year = match_19.group() if match_19 else None
                        
                    Wos_papers.append(l[i].text.split('\n')[0]+' : '+l[i].text.split('\n')[1]+' ('+year+')')
                
                page_count = int(driver.find_elements(By.CLASS_NAME, 'end-page.ng-star-inserted')[0].text)
                
                while page_count > 1:
                    driver.find_element(By.XPATH, '//*[@id="mat-tab-content-0-0"]/div/app-publications-tab/div/app-publications-placeholder/app-author-document-summary/div/div/div/div/div[2]/app-page-controls[2]/div/form/div/button[2]').click()
                    page_count -= 1
                    
                    driver.execute_script("window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });")
                    time.sleep(0.5)
                    driver.execute_script("window.scrollTo({ top: document.body.scrollHeight/10, behavior: 'smooth' });")
                    l = WebDriverWait(driver, 10).until(
                        EC.presence_of_all_elements_located((By.CLASS_NAME, 'data-section')))
                    driver.execute_script("window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });")
                    time.sleep(1)
                    driver.execute_script("window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });")
                    time.sleep(1)
                    l = WebDriverWait(driver, 10).until(
                        EC.presence_of_all_elements_located((By.CLASS_NAME, 'data-section')))
        
                    for i in range(len(l)):
                        match_20 = re.search(r'\b20\d{2}\b', l[i].text)
                
                        if match_20:
                            year = match_20.group()
                        else:
                            # Step 2: If not found, look for 19xx
                            match_19 = re.search(r'\b19\d{2}\b', l[i].text)
                            year = match_19.group() if match_19 else None
                            
                        Wos_papers.append(l[i].text.split('\n')[0]+' : '+l[i].text.split('\n')[1]+' ('+year+')')
                    
                if total_publications != len(Wos_papers):
                    again = True
                else:
                    again = False
                tries += 1
                if tries == 3:
                    break
            list_of_papers = json.dumps(Wos_papers)
            
            WoS_papers_list.loc[len(WoS_papers_list)] = [id, Name, len(Wos_papers), list_of_papers, total_citations_wos]
            if tries == 3 and again == True:
                print(f'WoS data for emp id {emp_ids[cnt]} not collected')
            else:
                print(f'WoS data for emp id {emp_ids[cnt]} collected')
            
        except Exception as e:
            print(f'Error processing ID {id}: {e}')
            WoS_papers_list.loc[len(WoS_papers_list)] = [id, None, None, None, None]
        
    cnt += 1 
    
# combining sopus and wos details
current_date = datetime.now()
df = Scopus_papers_list.copy()
df['WoS ID'] = WoS_papers_list['WoS ID']
df['WoS Paper Count'] = WoS_papers_list['WoS Paper Count']
df['WoS Papers'] = WoS_papers_list['WoS Papers']    
df['WoS Total Citations'] = WoS_papers_list['WoS Citations']
df.insert(1, "Designation", designation)
df.to_excel(path+'Scopus_WoS_Data_'+str(current_date.strftime("%d-%m-%Y"))+'.xlsx')
        
driver.quit()

# Saving the final df as a PDF using reportlab library
pdf_filename = path+'Faculty_Research_Scopus_WoS_'+str(current_date.strftime("%d-%m-%Y"))+'.pdf'
doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
styles = getSampleStyleSheet()
elements = []

# Add Title
title = Paragraph("Faculty Research Publication Report<br/><br/>"+str(current_date.strftime("%d/%m/%Y")), styles["Title"])
elements.append(title)
elements.append(Spacer(1, 20))

# Iterate over each faculty
for index, row in df.iterrows():
    name = row['Author Name']
    des = row['Designation']
    value = row.get('Scopus ID')
    scopus_id = int(value) if pd.notnull(value) else "Not Available"

    emp_id = int(row['Employee ID'])
    
    
    # Extract paper list
    value = row.get('Scopus Papers')
    try:
        papers_list = json.loads(value) if value else None
    except (TypeError, json.JSONDecodeError):
        papers_list = None

    # Count articles and conferences
    article_count = 0
    conference_count = 0
    Book_count = 0 
    
    
    if papers_list is not None:
        for sublist in papers_list:
            for paper in sublist:
                if 'Article' in paper.split(':')[0]:
                    article_count += 1
                elif 'Conference' in paper.split(':')[0]:
                    conference_count += 1
                elif 'Book' in paper.split(':')[0]:
                    Book_count += 1

    value = row['Scopus Paper Count']
    total_publications = int(value) if pd.notnull(value) else 0
    
    value = row['Scopus Citations by Year']

    if isinstance(value, str) and value.strip() != "":
        try:
            citation_data = json.loads(value)
        except json.JSONDecodeError:
            citation_data = None
    else:
        citation_data = None
    
    value = row.get('Scopus Publications by Year')
    try:
        publication_data = json.loads(value) if value else None
    except (TypeError, json.JSONDecodeError):
        publication_data = None
    if citation_data is not None:
        total_citations = sum([c[1] for c in citation_data])
    else:
        total_citations = 0
        
    value = row['Scopus h-index']
    h_index = int(value) if pd.notnull(value) else 0

    # Faculty Header (multi-line info)
    elements.append(Paragraph(f"Employee Name: <b>{name}</b>", styles['Normal']))
    elements.append(Spacer(1, 5))
    elements.append(Paragraph(f"Employee ID: <b>{emp_id}</b>", styles['Normal']))
    elements.append(Spacer(1, 5))
    elements.append(Paragraph(f"Designation: <b>{des}</b>", styles['Normal']))
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("Department: <b>CSE-1</b>", styles['Normal']))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("<b>Scopus Details:</b>", styles['Normal']))
    elements.append(Spacer(1, 15))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Scopus ID: {scopus_id}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Total Scopus Publications: {total_publications}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Scopus h-index: {h_index}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Scopus Articles: {article_count}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Scopus Conferences: {conference_count}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Scopus Books: {Book_count}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Total Citations in Scopus: {total_citations}", styles['Normal']))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Scopus Publications and Citations by Year:", styles['Normal']))
    elements.append(Spacer(1, 10))

    # Add publication vs citations table
    if citation_data is not None:
        pub_table_data = [['Year', 'Publications', 'Citations']]
        for year in range(int(current_date.strftime("%Y")), 2018, -1):
            pub = 0
            cit = 0
            for y, c in citation_data:
                if y == year:
                    cit = c
                    break
            for y, c in publication_data:
                if y == year:
                    pub = c
                    break
            #pub = sum(1 for sub in papers_list for p in sub if f"({year})" in p)
            pub_table_data.append([str(year), pub, cit])
    
        table = Table(pub_table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#d3d3d3')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.black),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold')
        ]))
    
        elements.append(table)

    elements.append(Spacer(1, 30))
    
    value = row['WoS ID']
    wos_id = value if pd.notnull(value) else 'Not Available'
    
    value = row['WoS Paper Count']
    total_wos_publications = int(value) if pd.notnull(value) else 0
    
    value = row['WoS Total Citations']
    total_wos_citations = int(value) if pd.notnull(value) else 0
    
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("<b>Web of Science Details:</b>", styles['Normal']))
    elements.append(Spacer(1, 15))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;WoS ID: {wos_id}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;WoS Publications: {total_wos_publications}", styles['Normal']))
    elements.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Total Citations in WoS: {total_wos_citations}", styles['Normal']))

    elements.append(PageBreak())

# Generate PDF
doc.build(elements)

