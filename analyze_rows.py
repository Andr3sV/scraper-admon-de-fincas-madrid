#!/usr/bin/env python3
"""
Script para analizar el contenido real de las filas de la tabla CAFMadrid
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

class CAFMadridRowAnalyzer:
    def __init__(self):
        self.url = "https://cafmadrid.es/su-administrador-esta-colegiado/#resultado"
        self.driver = None
        
    def setup_driver(self):
        """Configura el driver de Chrome"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def analyze_rows(self):
        """Analiza el contenido de las filas de la tabla"""
        try:
            print("🔍 Navegando a la página...")
            self.driver.get(self.url)
            time.sleep(5)
            
            print("🔍 Buscando botón de búsqueda...")
            search_button = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button.qbutton.medium.default"))
            )
            print("✅ Botón encontrado, haciendo clic...")
            
            # Hacer clic con JavaScript
            self.driver.execute_script("arguments[0].click();", search_button)
            print("✅ Clic exitoso")
            
            # Esperar resultados
            print("⏳ Esperando resultados...")
            time.sleep(10)
            
            # Obtener HTML
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Analizar estructura
            self.analyze_table_structure(soup)
            
        except Exception as e:
            print(f"❌ Error: {e}")
            
    def analyze_table_structure(self, soup):
        """Analiza la estructura de la tabla"""
        print("\n📊 ANALIZANDO ESTRUCTURA DE LA TABLA...")
        
        # Buscar tbody
        tbody = soup.find('tbody')
        if not tbody:
            print("❌ No se encontró tbody")
            return
            
        # Buscar filas
        rows = tbody.find_all('tr')
        print(f"📋 Total de filas encontradas: {len(rows)}")
        
        # Analizar las primeras 10 filas en detalle
        print(f"\n🔍 ANALIZANDO PRIMERAS 10 FILAS:")
        for i, row in enumerate(rows[:10]):
            print(f"\n--- FILA {i+1} ---")
            self.analyze_single_row(row, i+1)
            
        # Analizar algunas filas del medio
        if len(rows) > 20:
            print(f"\n🔍 ANALIZANDO FILAS DEL MEDIO (10-20):")
            for i, row in enumerate(rows[10:20]):
                print(f"\n--- FILA {i+11} ---")
                self.analyze_single_row(row, i+11)
                
        # Analizar algunas filas del final
        if len(rows) > 30:
            print(f"\n🔍 ANALIZANDO FILAS DEL FINAL:")
            for i, row in enumerate(rows[-10:]):
                print(f"\n--- FILA {len(rows)-9+i} ---")
                self.analyze_single_row(row, len(rows)-9+i)
                
    def analyze_single_row(self, row, row_number):
        """Analiza una fila individual"""
        try:
            # Buscar celdas
            cells = row.find_all(['td', 'th'])
            print(f"  Celdas encontradas: {len(cells)}")
            
            if len(cells) == 0:
                print("  ❌ Fila sin celdas")
                return
                
            # Analizar cada celda
            for j, cell in enumerate(cells):
                cell_text = cell.get_text(strip=True)
                cell_tag = cell.name
                cell_classes = cell.get('class', [])
                cell_id = cell.get('id', 'Sin ID')
                
                print(f"    Celda {j+1} ({cell_tag}):")
                print(f"      ID: {cell_id}")
                print(f"      Clases: {cell_classes}")
                print(f"      Texto: '{cell_text}'")
                print(f"      Longitud: {len(cell_text)}")
                
                # Si la celda tiene contenido, analizar más
                if cell_text:
                    # Buscar elementos dentro de la celda
                    inner_elements = cell.find_all(['div', 'span', 'p', 'a'])
                    if inner_elements:
                        print(f"      Elementos internos: {len(inner_elements)}")
                        for k, elem in enumerate(inner_elements[:3]):  # Solo los primeros 3
                            elem_text = elem.get_text(strip=True)
                            elem_tag = elem.name
                            elem_classes = elem.get('class', [])
                            print(f"        Elemento {k+1} ({elem_tag}): '{elem_text}' - Clases: {elem_classes}")
                            
            # Buscar elementos con clase "light"
            light_divs = row.find_all('div', class_='light')
            if light_divs:
                print(f"  ✅ Divs 'light' encontrados: {len(light_divs)}")
                for div in light_divs:
                    div_text = div.get_text(strip=True)
                    print(f"    Div light: '{div_text[:100]}...'")
            else:
                print("  ❌ No se encontraron divs 'light'")
                
        except Exception as e:
            print(f"  ❌ Error analizando fila: {e}")
            
    def close(self):
        """Cierra el driver"""
        if self.driver:
            self.driver.quit()
            
    def run(self):
        """Ejecuta el analizador"""
        try:
            print("🚀 Iniciando analizador de filas de CAFMadrid...")
            self.setup_driver()
            self.analyze_rows()
            print("\n✅ Análisis completado.")
        except Exception as e:
            print(f"❌ Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    analyzer = CAFMadridRowAnalyzer()
    analyzer.run()

if __name__ == "__main__":
    main()
