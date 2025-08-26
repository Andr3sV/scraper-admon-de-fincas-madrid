#!/usr/bin/env python3
"""
Scraper detallado para analizar exactamente qué elementos se encuentran en la página CAFMadrid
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
import json

class CAFMadridDetailedScraper:
    def __init__(self):
        self.url = "https://cafmadrid.es/su-administrador-esta-colegiado/#resultado"
        self.driver = None
        
    def setup_driver(self):
        """Configura el driver de Chrome con opciones de debug"""
        chrome_options = Options()
        # chrome_options.add_argument("--headless")  # Comentado para debug
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def analyze_page_structure(self):
        """Analiza la estructura de la página paso a paso"""
        try:
            print("🔍 Navegando a la página...")
            self.driver.get(self.url)
            
            # Esperar a que la página cargue
            time.sleep(5)
            
            print("\n📄 Analizando estructura inicial de la página...")
            
            # Obtener el HTML inicial
            page_source_initial = self.driver.page_source
            soup_initial = BeautifulSoup(page_source_initial, 'html.parser')
            
            # Buscar elementos clave antes del clic
            print("\n🔍 Elementos encontrados ANTES del clic:")
            self.analyze_elements(soup_initial, "INICIAL")
            
            # Buscar el botón de búsqueda
            print(f"\n🔍 Buscando botón de búsqueda...")
            try:
                search_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button.qbutton.medium.default"))
                )
                print("✅ Botón 'qbutton medium default' encontrado y clickeable")
                print(f"  Texto del botón: '{search_button.text}'")
                print(f"  Clases del botón: {search_button.get_attribute('class')}")
                
                # Hacer clic
                print("🖱️ Haciendo clic en botón de búsqueda...")
                search_button.click()
                
                # Esperar a que se carguen los resultados
                print("⏳ Esperando resultados...")
                time.sleep(8)  # Más tiempo para asegurar que carguen
                
                # Analizar la página después del clic
                print("\n📄 Analizando estructura DESPUÉS del clic...")
                page_source_after = self.driver.page_source
                soup_after = BeautifulSoup(page_source_after, 'html.parser')
                
                print("\n🔍 Elementos encontrados DESPUÉS del clic:")
                self.analyze_elements(soup_after, "DESPUÉS DEL CLIC")
                
                # Comparar cambios
                print("\n🔄 Analizando cambios en la página...")
                self.analyze_changes(soup_initial, soup_after)
                
            except Exception as e:
                print(f"❌ Error con botón de búsqueda: {e}")
                
            # Guardar HTML para análisis manual
            print(f"\n💾 Guardando HTML para análisis...")
            with open('page_before_click.html', 'w', encoding='utf-8') as f:
                f.write(page_source_initial)
            with open('page_after_click.html', 'w', encoding='utf-8') as f:
                f.write(page_source_after)
            print("✅ HTML guardado en 'page_before_click.html' y 'page_after_click.html'")
            
        except Exception as e:
            print(f"❌ Error durante el análisis: {e}")
            
    def analyze_elements(self, soup, stage):
        """Analiza los elementos encontrados en la página"""
        print(f"\n  📊 ANÁLISIS {stage}:")
        
        # 1. Buscar tbody
        tbody_elements = soup.find_all('tbody')
        print(f"    Tbody encontrados: {len(tbody_elements)}")
        for i, tbody in enumerate(tbody_elements):
            print(f"      Tbody {i+1}: ID: {tbody.get('id', 'Sin ID')} - Clase: {tbody.get('class', 'Sin clase')}")
            print(f"        Contenido: {tbody.get_text(strip=True)[:100]}...")
            
        # 2. Buscar divs con clase "light"
        light_divs = soup.find_all('div', class_='light')
        print(f"    Divs con clase 'light': {len(light_divs)}")
        for i, div in enumerate(light_divs):
            print(f"      Div light {i+1}: ID: {div.get('id', 'Sin ID')}")
            print(f"        Contenido: {div.get_text(strip=True)[:100]}...")
            
        # 3. Buscar tablas
        tables = soup.find_all('table')
        print(f"    Tablas encontradas: {len(tables)}")
        for i, table in enumerate(tables):
            table_id = table.get('id', 'Sin ID')
            table_class = table.get('class', 'Sin clase')
            rows = table.find_all('tr')
            print(f"      Tabla {i+1}: ID: {table_id} - Clase: {table_class} - Filas: {len(rows)}")
            
            # Mostrar primera fila como ejemplo
            if rows:
                first_row = rows[0]
                cells = first_row.find_all(['td', 'th'])
                print(f"        Primera fila: {[cell.get_text(strip=True) for cell in cells]}")
                
        # 4. Buscar cualquier elemento que contenga "administrador" o "colegiado"
        admin_elements = soup.find_all(string=lambda text: text and ('administrador' in text.lower() or 'colegiado' in text.lower()))
        print(f"    Elementos con 'administrador' o 'colegiado': {len(admin_elements)}")
        for i, elem in enumerate(admin_elements[:5]):  # Solo mostrar los primeros 5
            print(f"      Elemento {i+1}: {elem[:100]}...")
            
        # 5. Buscar scripts que puedan contener datos
        scripts = soup.find_all('script')
        relevant_scripts = []
        for script in scripts:
            script_content = script.get_text()
            if 'administrador' in script_content.lower() or 'colegiado' in script_content.lower():
                relevant_scripts.append(script_content)
        
        print(f"    Scripts relevantes: {len(relevant_scripts)}")
        for i, script in enumerate(relevant_scripts[:3]):  # Solo mostrar los primeros 3
            print(f"      Script {i+1}: {script[:200]}...")
            
    def analyze_changes(self, soup_before, soup_after):
        """Analiza los cambios entre antes y después del clic"""
        print("\n  🔄 CAMBIOS DETECTADOS:")
        
        # Comparar número de elementos
        tbody_before = len(soup_before.find_all('tbody'))
        tbody_after = len(soup_after.find_all('tbody'))
        print(f"    Tbody: {tbody_before} → {tbody_after}")
        
        light_divs_before = len(soup_before.find_all('div', class_='light'))
        light_divs_after = len(soup_after.find_all('div', class_='light'))
        print(f"    Divs 'light': {light_divs_before} → {light_divs_after}")
        
        tables_before = len(soup_before.find_all('table'))
        tables_after = len(soup_after.find_all('table'))
        print(f"    Tablas: {tables_before} → {tables_after}")
        
        # Buscar nuevos elementos
        if light_divs_after > light_divs_before:
            print(f"    ✅ Se agregaron {light_divs_after - light_divs_before} divs 'light'")
            
        # Buscar si hay algún mensaje de "no hay resultados" o similar
        no_results = soup_after.find_all(string=lambda text: text and ('no hay' in text.lower() or 'sin resultados' in text.lower()))
        if no_results:
            print(f"    ⚠️ Mensajes de 'no hay resultados': {len(no_results)}")
            for msg in no_results:
                print(f"      - {msg}")
                
    def close(self):
        """Cierra el driver"""
        if self.driver:
            self.driver.quit()
            
    def run(self):
        """Ejecuta el scraper detallado"""
        try:
            print("🚀 Iniciando scraper detallado de CAFMadrid...")
            self.setup_driver()
            self.analyze_page_structure()
            print("\n✅ Análisis detallado completado.")
            print("📁 Revisa los archivos HTML generados para análisis manual.")
        except Exception as e:
            print(f"❌ Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    scraper = CAFMadridDetailedScraper()
    scraper.run()

if __name__ == "__main__":
    main()
