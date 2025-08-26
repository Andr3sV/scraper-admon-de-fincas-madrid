#!/usr/bin/env python3
"""
Scraper final para extraer datos de administradores colegiados del CAFMadrid
Versión optimizada que procesa correctamente las filas encontradas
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

class CAFMadridFinalScraper:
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
            time.sleep(5)
            
            # Buscar el botón de búsqueda por la clase específica
            print("Buscando botón de búsqueda...")
            search_button = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button.qbutton.medium.default"))
            )
            print("Botón encontrado, haciendo clic...")
            
            # Hacer clic con JavaScript para evitar problemas de interceptación
            self.driver.execute_script("arguments[0].click();", search_button)
            print("✅ Clic exitoso")
            
            # Esperar a que se carguen los resultados
            print("Esperando resultados...")
            time.sleep(10)  # Más tiempo para asegurar que carguen todos
            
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
            
        # Buscar todas las filas de tabla
        rows = tbody.find_all('tr')
        print(f"Encontradas {len(rows)} filas en el tbody")
        
        # Procesar cada fila
        processed_count = 0
        for i, row in enumerate(rows):
            try:
                # Buscar celdas en la fila
                cells = row.find_all(['td', 'th'])
                
                # Saltar filas de encabezado (th) o filas con muy pocas celdas
                if len(cells) < 3 or row.find('th'):
                    continue
                
                # Extraer datos de la fila
                contact_data = self.extract_from_table_row(cells)
                if contact_data and self.is_valid_contact(contact_data):
                    self.data.append(contact_data)
                    processed_count += 1
                    
                    # Mostrar progreso cada 100 contactos
                    if processed_count % 100 == 0:
                        print(f"Procesados {processed_count} contactos...")
                        
            except Exception as e:
                if i < 10:  # Solo mostrar errores de las primeras filas para debug
                    print(f"Error procesando fila {i+1}: {e}")
                continue
        
        print(f"Se extrajeron {len(self.data)} registros exitosamente de {len(rows)} filas procesadas")
        
    def extract_from_table_row(self, cells):
        """Extrae datos de una fila de tabla"""
        try:
            # Obtener texto de cada celda y limpiar
            cell_texts = []
            for cell in cells:
                text = cell.get_text(strip=True)
                # Limpiar texto de espacios extra y caracteres especiales
                text = re.sub(r'\s+', ' ', text).strip()
                if text:
                    cell_texts.append(text)
            
            if len(cell_texts) < 3:
                return None
                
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
                    
                # Buscar número de colegiado (patrón: solo números, 3-6 dígitos)
                if re.match(r'^\d{3,6}$', text):
                    if not num_colegiado:
                        num_colegiado = text
                        
                # Buscar código postal (patrón: exactamente 5 dígitos)
                elif re.match(r'^\d{5}$', text):
                    codigo_postal = text
                    
                # Buscar teléfono (patrón: 9 dígitos con o sin espacios/guiones)
                elif re.match(r'^\d{3}[\s-]?\d{3}[\s-]?\d{3}$', text):
                    telefono = text
                    
                # Buscar provincia (lista de provincias españolas)
                elif text.lower() in ['madrid', 'barcelona', 'valencia', 'sevilla', 'alicante', 'málaga', 'murcia', 'bilbao', 'las palmas', 'granada', 'zaragoza', 'córdoba', 'valladolid', 'toledo', 'cuenca', 'guadalajara', 'soria', 'segovia', 'ávila', 'salamanca', 'león', 'palencia', 'burgos', 'la rioja', 'navarra', 'huesca', 'teruel', 'castellón', 'tarragona', 'lerida', 'gerona', 'huelva', 'cádiz', 'málaga', 'jaén', 'granada', 'almería', 'murcia', 'albacete', 'ciudad real', 'badajoz', 'cáceres', 'ourense', 'lugo', 'pontevedra', 'la coruña', 'asturias', 'cantabria', 'vizcaya', 'guipúzcoa', 'álava', 'navarra', 'la rioja', 'soria', 'segovia', 'ávila', 'salamanca', 'león', 'palencia', 'burgos', 'zamora', 'valladolid', 'palencia', 'burgos', 'soria', 'segovia', 'ávila', 'salamanca', 'león', 'palencia', 'burgos', 'zamora', 'valladolid', 'palencia', 'burgos', 'soria', 'segovia', 'ávila', 'salamanca', 'león', 'palencia', 'burgos', 'zamora', 'valladolid']:
                    provincia = text
                    
                # Buscar población (ciudades principales)
                elif text.lower() in ['madrid', 'barcelona', 'valencia', 'sevilla', 'alicante', 'málaga', 'murcia', 'bilbao', 'las palmas', 'granada', 'zaragoza', 'córdoba', 'valladolid', 'toledo', 'cuenca', 'guadalajara', 'soria', 'segovia', 'ávila', 'salamanca', 'león', 'palencia', 'burgos', 'logroño', 'pamplona', 'huesca', 'teruel', 'castellón', 'tarragona', 'lerida', 'gerona', 'huelva', 'cádiz', 'jaén', 'almería', 'albacete', 'ciudad real', 'badajoz', 'cáceres', 'ourense', 'lugo', 'pontevedra', 'la coruña', 'oviedo', 'santander', 'bilbao', 'san sebastián', 'vitoria', 'pamplona', 'logroño', 'huesca', 'teruel', 'castellón', 'tarragona', 'lerida', 'gerona', 'huelva', 'cádiz', 'jaén', 'almería', 'albacete', 'ciudad real', 'badajoz', 'cáceres', 'ourense', 'lugo', 'pontevedra', 'la coruña', 'oviedo', 'santander', 'bilbao', 'san sebastián', 'vitoria']:
                    if not provincia:  # Solo asignar si no hay provincia
                        poblacion = text
                        
                # Buscar dirección (texto largo que no es nombre)
                elif len(text) > 15 and not re.match(r'^\d+$', text):
                    if not direccion:
                        direccion = text
                        
                # Buscar nombre (formato nombre apellido, al menos 2 palabras)
                elif re.match(r'^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+', text) and len(text.split()) >= 2:
                    if not nombre:
                        nombre = text
            
            # Si no se encontró nombre, usar el primer elemento que parezca nombre
            if not nombre and cell_texts:
                for text in cell_texts:
                    if re.match(r'^[A-ZÁÉÍÓÚÑ]', text) and len(text.split()) >= 2 and not re.match(r'^\d+', text):
                        nombre = text
                        break
            
            # Si no se encontró dirección, usar elementos que no sean otros campos
            if not direccion:
                for text in cell_texts:
                    if (text not in [nombre, num_colegiado, codigo_postal, poblacion, provincia, telefono] and 
                        len(text) > 10 and not re.match(r'^\d+$', text)):
                        direccion = text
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
            
    def is_valid_contact(self, contact_data):
        """Verifica si un contacto es válido (tiene al menos nombre o número de colegiado)"""
        return contact_data['Nombre'] or contact_data['Nº Colegiado']
        
    def save_to_csv(self, filename="administradores_colegiados.csv"):
        """Guarda los datos en un archivo CSV"""
        if self.data:
            df = pd.DataFrame(self.data)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"Datos guardados en {filename}")
            
            # Mostrar estadísticas
            print(f"\n📊 ESTADÍSTICAS:")
            print(f"  Total de contactos: {len(df)}")
            print(f"  Con nombre: {len(df[df['Nombre'] != ''])}")
            print(f"  Con número colegiado: {len(df[df['Nº Colegiado'] != ''])}")
            print(f"  Con dirección: {len(df[df['Dirección'] != ''])}")
            print(f"  Con código postal: {len(df[df['Código Postal'] != ''])}")
            print(f"  Con población: {len(df[df['Población'] != ''])}")
            print(f"  Con provincia: {len(df[df['Provincia'] != ''])}")
            print(f"  Con teléfono: {len(df[df['Teléfono'] != ''])}")
            
            # Mostrar primeros 5 contactos como ejemplo
            print(f"\n📋 PRIMEROS 5 CONTACTOS:")
            print(df.head().to_string(index=False))
            
        else:
            print("No hay datos para guardar")
            
    def close(self):
        """Cierra el driver"""
        if self.driver:
            self.driver.quit()
            
    def run(self):
        """Ejecuta el scraper completo"""
        try:
            print("🚀 Iniciando scraper final de CAFMadrid...")
            self.setup_driver()
            self.extract_data()
            self.save_to_csv()
            print("✅ ¡Scraping completado exitosamente!")
        except Exception as e:
            print(f"❌ Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    scraper = CAFMadridFinalScraper()
    scraper.run()

if __name__ == "__main__":
    main()
