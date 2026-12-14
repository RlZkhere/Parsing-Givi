from configurazione import *
def scrivi_file(nome_file,valore,link):
 with open(nome_file+'.csv','a') as file:
  for x in valore:
   print(link+';'+x,file=file)     
def scrivi_log(log):
 with open('log.csv','a') as file:
  print(log,file=file)
def chiudi_finestra():
 browser.close()
 browser.switch_to.window(browser.window_handles[0]) 
def pagina_caricata(tempo,tipo):
 try:
  assert WebDriverWait(browser,tempo).until(EC.presence_of_element_located(tipo))
  return 0
 except (TimeoutException,AssertionError):
  return 1
def recupero_accessori(link):
 codici_accessori=[]
 try:
  pulsante_accessori=browser.find_elements(By.XPATH,"//a[text()='OPTIONAL']")[0]
  browser.execute_script("arguments[0].click();", pulsante_accessori)  
  time.sleep(2)
 except IndexError:
  scrivi_log('[WARNING] Pulsante accessori non trovato per link: '+link)
 try:
  lista_accessori=browser.find_elements(By.XPATH,"//div[contains(@class,'GiviOptional')]")[0].find_elements(By.CLASS_NAME,'slick-track')[0].find_elements(By.CLASS_NAME,'rel_desc') 
 except Exception:
  lista_accessori=[]
  scrivi_log('[ERRORE] Lista accessori non trovata per link: '+link)  
 for accessorio in lista_accessori:
  try:
   cod_accessorio=accessorio.find_element(By.TAG_NAME,'a').get_attribute('innerText').replace('\n',' ') #IN QUESTO MODO PREDISPONGO PER RECUPERARE SOLAMENTE IL CODICE DEL PRODOTTO
   if ' ' in cod_accessorio:
    cod_accessorio=cod_accessorio.split(' ')[0]   
   if cod_accessorio not in codici_accessori:
    codici_accessori.append(cod_accessorio)       
  except Exception:
   scrivi_log('[WARNING] Accessorio non recuperato per link: '+link)
 return codici_accessori   
def recupero_specifiche(link): #QUA DEVO CREARE RECUPERO DELLE SPECIFICHE
 lista_dati_specifiche=[]
 lista_specifiche=[]
 try:
  lista_specifiche=browser.find_elements(By.XPATH,"//img[contains(@src,'icone_caratteristiche')]")
 except NoSuchElementException:
  scrivi_log('[WARNING] Nessuna specifica trovata per link: '+link)
 for el_specifica in lista_specifiche: #NON TUTTI GLI ELEMENTI HANNO ELEMENTO PADRE CHE HA SCRITTO CHE TIPO DI SPECIFICA E IL FIGLIO
  link_specifica=el_specifica.get_attribute('src')
  try:
   nome_specifica=el_specifica.find_element(By.XPATH,"..").get_attribute('caratteristica')
   assert nome_specifica is not None 
  except (AssertionError,NoSuchElementException):
   nome_specifica=''
  riga_unisci=nome_specifica+';'+link_specifica 
  lista_dati_specifiche.append(riga_unisci)
 return lista_dati_specifiche 
def recupera_dati(url): #APRE LINK E RECUPERA DATI DELL ARTICOLO
 lista_dati=[]
 lista_correlati=[]
 browser.execute_script(f"window.open('{url}')")
 browser.switch_to.window(browser.window_handles[1])
 try:
  x=pagina_caricata(10,(By.CLASS_NAME,'cod-scheda'))
  if x == 1:
   y=pagina_caricata(10,(By.CLASS_NAME,'view_desktop'))
   if y == 1:
    scrivi_log('[ERRORE] Problema nel recupero dati al link: '+url)
    chiudi_finestra()
    return 0 
  try: #RECUPERA NOME PRODOTTO ALTRIMENTI METTE LA VARIABILE VUOTA
   assert browser.find_elements(By.CLASS_NAME,'cod-scheda')[0].get_attribute('innerText').strip()
   nome_prodotto=browser.find_elements(By.CLASS_NAME,'cod-scheda')[0].get_attribute('innerText').replace('\n',' ').replace(';',',').strip()
  except (IndexError,AssertionError):
   nome_prodotto=''   
   scrivi_log('[WARNING] Errore recupero nome prodotto link: '+url)
  try:
   descrizione=browser.find_element(By.XPATH,"//div[contains(@class,'testo_prodotto_')]")
  except NoSuchElementException:
   try:
    descrizione=browser.find_element(By.XPATH,"//*[contains(text(),'GUIDA ALLE TAGLIE')]")
   except Exception:
    descrizione=''
    scrivi_log('[ERRORE] Descrizione non trovata per link:'+url)
  if descrizione != '':
   descrizione=descrizione.get_attribute('innerText').replace('\n',' ').replace(';',',')      
  lista_dati.append(nome_prodotto+';'+descrizione)
  lista_correlati=recupero_accessori(url)
  lista_specifiche=recupero_specifiche(url)
  scrivi_file('correlati',lista_correlati,url)
  scrivi_file('specifiche',lista_specifiche,url)
  scrivi_file('dati',lista_dati,url)
 except Exception as e:
  scrivi_log('[ERRORE] : '+str(e) + 'per link: '+url)   
 if len(browser.window_handles) > 1:
  browser.switch_to.window(browser.window_handles[1])
  chiudi_finestra() 
browser.get('https://www.givi.it/')
x=pagina_caricata(10,(By.XPATH,"//button[text()='Rifiuta']"))  #NON E FONDAMENTALE PERCHE NON E DETTO CHE CI SIANO SEMPRE I COOKIES
if x == 1:
 scrivi_log('[WARNING] Scelta cookie non presente')   
else:
 browser.find_element(By.XPATH,"//button[text()='Rifiuta']").click()
link_finali=set()
for link_finale in listalink:
  link_pagina='https://www.givi.it/prodotti-givi/caschi-moto-e-scooter/'+link_finale
  browser.get(link_pagina)
  x=pagina_caricata(10,(By.ID,'titcat'))
  if x == 1:
   try:
    browser.find_element(By.XPATH,"//a[contains(@href,'prodotti') and contains(@href,'givi.it')]") #SE NON E PRESENTE IL TITOLO CATEGORIA CONTROLLA CHE CI SIANO LINK CHE PUNTANO A PRODOTTI GIVI
   except NoSuchElementException:
    scrivi_log('[ERROR] Errore apertura link categoria: '+link_pagina)
    continue 
  lista_link_articoli=browser.find_element(By.ID,'elencoProdotti').find_elements(By.XPATH,".//a[contains(@href,'prodotti') and contains(@href,'givi.it')]")
  for link_articolo in lista_link_articoli:
   link=link_articolo.get_attribute('href')
   if link not in link_finali:
    recupera_dati(link)       
    link_finali.add(link)