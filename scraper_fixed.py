#!/usr/bin/env python3
"""
Scraper corregido para extraer datos de administradores colegiados del CAFMadrid
Maneja el problema de clic interceptado y usa JavaScript para hacer clic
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

class CAFMadridFixedScraper:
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
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def extract_data(self):
        """Extrae todos los datos de la página"""
        try:
            print("Navegando a la página...")
            self.driver.get(self.url)
            
            # Esperar a que la página cargue completamente
            time.sleep(5)
            
            # Buscar el botón de búsqueda por la clase específica
            print("Buscando botón de búsqueda...")
            search_button = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button.qbutton.medium.default"))
            )
            print("Botón encontrado, intentando hacer clic...")
            
            # Intentar diferentes métodos para hacer clic
            try:
                # Método 1: Clic normal
                search_button.click()
                print("✅ Clic exitoso con método normal")
            except Exception as e1:
                print(f"⚠️ Clic normal falló: {e1}")
                try:
                    # Método 2: Clic con JavaScript
                    self.driver.execute_script("arguments[0].click();", search_button)
                    print("✅ Clic exitoso con JavaScript")
                except Exception as e2:
                    print(f"⚠️ Clic con JavaScript falló: {e2}")
                    try:
                        # Método 3: Scroll y clic
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", search_button)
                        time.sleep(1)
                        search_button.click()
                        print("✅ Clic exitoso con scroll")
                    except Exception as e3:
                        print(f"⚠️ Clic con scroll falló: {e3}")
                        # Método 4: Simular clic con Enter
                        search_button.send_keys('\n')
                        print("✅ Clic simulado con Enter")
            
            # Esperar a que se carguen los resultados
            print("Esperando resultados...")
            time.sleep(8)
            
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
            # Intentar buscar en otros lugares
            print("Buscando alternativas...")
            self.search_alternative_containers(soup)
            return
            
        # Buscar todos los contenedores con clase "light" que contienen cada contacto
        contact_containers = tbody.find_all('div', class_='light')
        
        if not contact_containers:
            print("No se encontraron divs 'light' en el tbody")
            # Buscar en el tbody directamente
            self.search_in_tbody_directly(tbody)
            return
        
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
        
    def search_alternative_containers(self, soup):
        """Busca contenedores alternativos si no se encuentra el tbody"""
        print("🔍 Buscando contenedores alternativos...")
        
        # Buscar cualquier div que pueda contener contactos
        all_divs = soup.find_all('div')
        print(f"Total de divs encontrados: {len(all_divs)}")
        
        # Buscar divs que contengan texto relacionado con administradores
        admin_divs = []
        for div in all_divs:
            div_text = div.get_text(strip=True)
            if len(div_text) > 20 and any(word in div_text.lower() for word in ['administrador', 'colegiado', 'calle', 'madrid']):
                admin_divs.append(div)
        
        print(f"Divs potencialmente relevantes: {len(admin_divs)}")
        
        # Procesar los divs relevantes
        for i, div in enumerate(admin_divs[:10]):  # Solo los primeros 10
            try:
                contact_data = self.extract_contact_data(div)
                if contact_data:
                    self.data.append(contact_data)
                    print(f"✅ Contacto extraído del div alternativo {i+1}")
            except Exception as e:
                print(f"Error procesando div alternativo {i+1}: {e}")
                
    def search_in_tbody_directly(self, tbody):
        """Busca datos directamente en el tbody"""
        print("🔍 Buscando datos directamente en el tbody...")
        
        # Buscar filas de tabla
        rows = tbody.find_all('tr')
        print(f"Filas encontradas en tbody: {len(rows)}")
        
        for row in rows:
            try:
                # Buscar celdas
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:  # Al menos 3 celdas para ser relevante
                    contact_data = self.extract_from_table_row(cells)
                    if contact_data:
                        self.data.append(contact_data)
            except Exception as e:
                print(f"Error procesando fila: {e}")
                
    def extract_from_table_row(self, cells):
        """Extrae datos de una fila de tabla"""
        try:
            # Obtener texto de cada celda
            cell_texts = [cell.get_text(strip=True) for cell in cells]
            
            # Inicializar variables
            nombre = ""
            num_colegiado = ""
            direccion = ""
            codigo_postal = ""
            poblacion = ""
            provincia = ""
            telefono = ""
            
            # Procesar cada celda
            for text in cell_texts:
                if not text:
                    continue
                    
                # Buscar número de colegiado
                if re.match(r'^\d+$', text):
                    if not num_colegiado:
                        num_colegiado = text
                        
                # Buscar código postal
                elif re.match(r'^\d{5}$', text):
                    codigo_postal = text
                    
                # Buscar teléfono
                elif re.match(r'^\d{3}[\s-]?\d{3}[\s-]?\d{3}$', text):
                    telefono = text
                    
                # Buscar provincia
                elif text.lower() in ['madrid', 'barcelona', 'valencia', 'sevilla', 'alicante', 'málaga', 'murcia']:
                    provincia = text
                    
                # Buscar población
                elif text.lower() in ['madrid', 'barcelona', 'valencia', 'sevilla', 'alicante', 'málaga', 'murcia']:
                    if not provincia:
                        poblacion = text
                        
                # Buscar dirección (texto largo)
                elif len(text) > 10 and not re.match(r'^\d+$', text):
                    if not direccion:
                        direccion = text
                        
                # Buscar nombre (formato nombre apellido)
                elif re.match(r'^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+', text):
                    if not nombre:
                        nombre = text
            
            # Si no se encontró nombre, usar el primer elemento que parezca nombre
            if not nombre and cell_texts:
                for text in cell_texts:
                    if re.match(r'^[A-ZÁÉÍÓÚÑ]', text) and len(text.split()) >= 2:
                        nombre = text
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
            print(f"Error extrayendo datos de fila: {e}")
            return None
        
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
            print("Iniciando scraper corregido de CAFMadrid...")
            self.setup_driver()
            self.extract_data()
            self.save_to_csv()
            print("¡Scraping completado exitosamente!")
        except Exception as e:
            print(f"Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    scraper = CAFMadridFixedScraper()
    scraper.run()

if __name__ == "__main__":
    main()
