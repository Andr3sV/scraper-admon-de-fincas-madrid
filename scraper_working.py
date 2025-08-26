#!/usr/bin/env python3
"""
Scraper funcional para extraer datos de administradores colegiados del CAFMadrid
Versión final que parsea correctamente el formato de datos encontrado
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

class CAFMadridWorkingScraper:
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
                if len(cells) < 2 or row.find('th'):
                    continue
                
                # Extraer datos de la fila (formato: 2 celdas)
                contact_data = self.extract_from_two_cells(cells)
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
        
    def extract_from_two_cells(self, cells):
        """Extrae datos de una fila con 2 celdas"""
        try:
            if len(cells) < 2:
                return None
                
            # Celda 1: Nombre y Nº Colegiado
            cell1_text = cells[0].get_text(strip=True)
            
            # Celda 2: Dirección, Código postal, Población, Provincia, Teléfono
            cell2_text = cells[1].get_text(strip=True)
            
            # Extraer datos de la celda 1
            nombre = self.extract_nombre(cell1_text)
            num_colegiado = self.extract_num_colegiado(cell1_text)
            
            # Extraer datos de la celda 2
            direccion = self.extract_direccion(cell2_text)
            codigo_postal = self.extract_codigo_postal(cell2_text)
            poblacion = self.extract_poblacion(cell2_text)
            provincia = self.extract_provincia(cell2_text)
            telefono = self.extract_telefono(cell2_text)
            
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
            print(f"Error extrayendo datos de dos celdas: {e}")
            return None
            
    def extract_nombre(self, text):
        """Extrae el nombre del texto de la celda 1"""
        # Buscar después de "Nombre:"
        match = re.search(r'Nombre:\s*(.+?)(?=Nº Colegiado:|$)', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""
        
    def extract_num_colegiado(self, text):
        """Extrae el número de colegiado del texto de la celda 1"""
        # Buscar después de "Nº Colegiado:"
        match = re.search(r'Nº Colegiado:\s*(\d+)', text, re.IGNORECASE)
        if match:
            return match.group(1)
        return ""
        
    def extract_direccion(self, text):
        """Extrae la dirección del texto de la celda 2"""
        # Buscar después de "Dirección:"
        match = re.search(r'Dirección:\s*(.+?)(?=Código postal:|$)', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""
        
    def extract_codigo_postal(self, text):
        """Extrae el código postal del texto de la celda 2"""
        # Buscar después de "Código postal:"
        match = re.search(r'Código postal:\s*(\d+)', text, re.IGNORECASE)
        if match:
            return match.group(1)
        return ""
        
    def extract_poblacion(self, text):
        """Extrae la población del texto de la celda 2"""
        # Buscar después de "Población:"
        match = re.search(r'Población:\s*(.+?)(?=Provincia:|$)', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""
        
    def extract_provincia(self, text):
        """Extrae la provincia del texto de la celda 2"""
        # Buscar después de "Provincia:"
        match = re.search(r'Provincia:\s*(.+?)(?=Teléfono:|$)', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""
        
    def extract_telefono(self, text):
        """Extrae el teléfono del texto de la celda 2"""
        # Buscar después de "Teléfono:"
        match = re.search(r'Teléfono:\s*(\d+)', text, re.IGNORECASE)
        if match:
            return match.group(1)
        return ""
        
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
            print("🚀 Iniciando scraper funcional de CAFMadrid...")
            self.setup_driver()
            self.extract_data()
            self.save_to_csv()
            print("✅ ¡Scraping completado exitosamente!")
        except Exception as e:
            print(f"❌ Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    scraper = CAFMadridWorkingScraper()
    scraper.run()

if __name__ == "__main__":
    main()
