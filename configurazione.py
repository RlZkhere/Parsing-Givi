listalink=['caschi-flip-back','caschi-flip-up','caschi-integrali-per-moto','caschi-jet','caschi-demi-jet']
import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import *
import pytest
import time
import traceback
opzioni=Options()
opzioni.add_argument('headless')
opzioni.add_argument('start-maximized')
browser=webdriver.Chrome(options=opzioni)