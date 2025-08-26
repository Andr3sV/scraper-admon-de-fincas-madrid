#!/usr/bin/env python3
"""
Scraper para extraer datos de administradores colegiados del CAFMadrid
Extrae: Nombre, Nº Colegiado, Dirección, Código Postal, Población, Provincia, Teléfono
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import re

class CAFMadridScraper:
    def __init__(self):
        self.url = "https://cafmadrid.es/su-administrador-esta-colegiado/#resultado"
        self.driver = None
        self.data = []
        
    def setup_driver(self):
        """Configura el driver de Chrome con opciones optimizadas"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Ejecutar en segundo plano
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def extract_data(self):
        """Extrae todos los datos de la página"""
        try:
            print("Navegando a la página...")
            self.driver.get(self.url)
            
            # Esperar a que la página cargue completamente
            time.sleep(3)
            
            # Buscar el botón de búsqueda por la clase específica
            print("Buscando botón de búsqueda...")
            search_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.qbutton.medium.default"))
            )
            print("Botón encontrado, haciendo clic...")
            search_button.click()
            
            # Esperar a que se carguen los resultados
            print("Esperando resultados...")
            time.sleep(5)
            
            # Obtener el HTML de la página
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Buscar la tabla de resultados
            print("Extrayendo datos...")
            self.parse_results(soup)
            
        except Exception as e:
            print(f"Error durante la extracción: {e}")
            
    def parse_results(self, soup):
        """Parsea los resultados de la búsqueda"""
        # Buscar el tbody que contiene los resultados
        tbody = soup.find('tbody')
        
        if not tbody:
            print("No se encontró el tbody con los resultados")
            return
            
        # Buscar todos los contenedores con clase "light" que contienen cada contacto
        contact_containers = tbody.find_all('div', class_='light')
        
        print(f"Encontrados {len(contact_containers)} contactos")
        
        for container in contact_containers:
            try:
                # Extraer datos del contenedor
                contact_data = self.extract_contact_data(container)
                if contact_data:
                    self.data.append(contact_data)
                    
            except Exception as e:
                print(f"Error procesando contacto: {e}")
                continue
        
        print(f"Se extrajeron {len(self.data)} registros exitosamente")
        
    def extract_contact_data(self, container):
        """Extrae los datos de un contacto individual"""
        try:
            # Buscar todos los elementos de texto dentro del contenedor
            text_elements = container.get_text(separator='|', strip=True)
            
            # Dividir por el separador y limpiar
            parts = [part.strip() for part in text_elements.split('|') if part.strip()]
            
            # Inicializar variables
            nombre = ""
            num_colegiado = ""
            direccion = ""
            codigo_postal = ""
            poblacion = ""
            provincia = ""
            telefono = ""
            
            # Procesar cada parte para extraer información
            for part in parts:
                part = part.strip()
                
                # Buscar número de colegiado (patrón: números)
                if re.match(r'^\d+$', part):
                    if not num_colegiado:
                        num_colegiado = part
                        
                # Buscar código postal (patrón: 5 dígitos)
                elif re.match(r'^\d{5}$', part):
                    codigo_postal = part
                    
                # Buscar teléfono (patrón: 9 dígitos con o sin espacios)
                elif re.match(r'^\d{3}[\s-]?\d{3}[\s-]?\d{3}$', part):
                    telefono = part
                    
                # Buscar provincia (lista de provincias españolas)
                elif part.lower() in ['madrid', 'barcelona', 'valencia', 'sevilla', 'alicante', 'málaga', 'murcia', 'bilbao', 'las palmas', 'granada']:
                    provincia = part
                    
                # Buscar población (ciudades principales)
                elif part.lower() in ['madrid', 'barcelona', 'valencia', 'sevilla', 'alicante', 'málaga', 'murcia', 'bilbao', 'las palmas', 'granada', 'zaragoza', 'córdoba', 'valladolid']:
                    if not provincia:  # Solo asignar si no hay provincia
                        poblacion = part
                        
                # La dirección suele ser el texto más largo que no es nombre
                elif len(part) > 10 and not re.match(r'^\d+$', part):
                    if not direccion:
                        direccion = part
                        
                # El nombre suele ser el primer elemento con formato "Nombre Apellido"
                elif re.match(r'^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+', part):
                    if not nombre:
                        nombre = part
            
            # Si no se encontró nombre, usar el primer elemento que parezca nombre
            if not nombre and parts:
                for part in parts:
                    if re.match(r'^[A-ZÁÉÍÓÚÑ]', part) and len(part.split()) >= 2:
                        nombre = part
                        break
            
            # Si no se encontró dirección, usar elementos que no sean otros campos
            if not direccion:
                for part in parts:
                    if (part not in [nombre, num_colegiado, codigo_postal, poblacion, provincia, telefono] and 
                        len(part) > 5 and not re.match(r'^\d+$', part)):
                        direccion = part
                        break
            
            return {
                'Nombre': nombre,
                'Nº Colegiado': num_colegiado,
                'Dirección': direccion,
                'Código Postal': codigo_postal,
                'Población': poblacion,
                'Provincia': provincia,
                'Teléfono': telefono
            }
            
        except Exception as e:
            print(f"Error extrayendo datos del contacto: {e}")
            return None
        
    def save_to_csv(self, filename="administradores_colegiados.csv"):
        """Guarda los datos en un archivo CSV"""
        if self.data:
            df = pd.DataFrame(self.data)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"Datos guardados en {filename}")
        else:
            print("No hay datos para guardar")
            
    def close(self):
        """Cierra el driver"""
        if self.driver:
            self.driver.quit()
            
    def run(self):
        """Ejecuta el scraper completo"""
        try:
            print("Iniciando scraper de CAFMadrid...")
            self.setup_driver()
            self.extract_data()
            self.save_to_csv()
            print("¡Scraping completado exitosamente!")
        except Exception as e:
            print(f"Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    scraper = CAFMadridScraper()
    scraper.run()

if __name__ == "__main__":
    main()
