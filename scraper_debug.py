#!/usr/bin/env python3
"""
Scraper de debug para analizar la estructura de la página CAFMadrid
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

class CAFMadridDebugScraper:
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
        
    def debug_page_structure(self):
        """Analiza la estructura de la página paso a paso"""
        try:
            print("🔍 Navegando a la página...")
            self.driver.get(self.url)
            
            # Esperar a que la página cargue
            time.sleep(5)
            
            print("\n📄 Analizando estructura de la página...")
            
            # Obtener el HTML completo
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Buscar elementos clave
            print("\n🔍 Buscando elementos clave...")
            
            # 1. Buscar formularios
            forms = soup.find_all('form')
            print(f"📝 Formularios encontrados: {len(forms)}")
            for i, form in enumerate(forms):
                print(f"  Formulario {i+1}: {form.get('id', 'Sin ID')} - {form.get('class', 'Sin clase')}")
                
            # 2. Buscar botones de búsqueda
            search_buttons = soup.find_all('button')
            print(f"\n🔘 Botones encontrados: {len(search_buttons)}")
            for i, button in enumerate(search_buttons):
                button_text = button.get_text(strip=True)
                button_id = button.get('id', 'Sin ID')
                button_class = button.get('class', 'Sin clase')
                print(f"  Botón {i+1}: '{button_text}' - ID: {button_id} - Clase: {button_class}")
                
            # 3. Buscar inputs
            inputs = soup.find_all('input')
            print(f"\n📝 Inputs encontrados: {len(inputs)}")
            for i, input_elem in enumerate(inputs):
                input_type = input_elem.get('type', 'Sin tipo')
                input_name = input_elem.get('name', 'Sin nombre')
                input_id = input_elem.get('id', 'Sin ID')
                print(f"  Input {i+1}: Tipo: {input_type} - Nombre: {input_name} - ID: {input_id}")
                
            # 4. Buscar tablas
            tables = soup.find_all('table')
            print(f"\n📊 Tablas encontradas: {len(tables)}")
            for i, table in enumerate(tables):
                table_id = table.get('id', 'Sin ID')
                table_class = table.get('class', 'Sin clase')
                rows = table.find_all('tr')
                print(f"  Tabla {i+1}: ID: {table_id} - Clase: {table_class} - Filas: {len(rows)}")
                
            # 5. Buscar divs con ID específico
            resultado_div = soup.find('div', {'id': 'resultado'})
            if resultado_div:
                print(f"\n✅ Div 'resultado' encontrado")
                print(f"  Contenido: {resultado_div.get_text(strip=True)[:200]}...")
            else:
                print(f"\n❌ Div 'resultado' NO encontrado")
                
            # 6. Buscar cualquier div que contenga "resultado"
            divs_with_resultado = soup.find_all('div', string=lambda text: text and 'resultado' in text.lower())
            print(f"\n🔍 Divs con 'resultado': {len(divs_with_resultado)}")
            
            # 7. Buscar scripts que puedan contener datos
            scripts = soup.find_all('script')
            print(f"\n📜 Scripts encontrados: {len(scripts)}")
            for i, script in enumerate(scripts):
                script_content = script.get_text()
                if 'administrador' in script_content.lower() or 'colegiado' in script_content.lower():
                    print(f"  Script {i+1} relevante encontrado")
                    print(f"    Contenido: {script_content[:200]}...")
                    
            # 8. Intentar hacer clic en botones de búsqueda
            print(f"\n🔍 Intentando interacciones...")
            
            # Buscar botón de búsqueda por texto
            try:
                search_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Buscar')]"))
                )
                print("✅ Botón 'Buscar' encontrado y clickeable")
                
                # Hacer clic
                print("🖱️ Haciendo clic en botón de búsqueda...")
                search_button.click()
                
                # Esperar y analizar cambios
                time.sleep(5)
                print("⏳ Esperando resultados...")
                
                # Analizar la página después del clic
                page_source_after = self.driver.page_source
                soup_after = BeautifulSoup(page_source_after, 'html.parser')
                
                # Buscar cambios
                resultado_div_after = soup_after.find('div', {'id': 'resultado'})
                if resultado_div_after:
                    print("✅ Div 'resultado' encontrado después del clic")
                    print(f"  Contenido: {resultado_div_after.get_text(strip=True)[:300]}...")
                    
                    # Buscar tablas en el resultado
                    tables_in_result = resultado_div_after.find_all('table')
                    print(f"  Tablas en resultado: {len(tables_in_result)}")
                    
                    for i, table in enumerate(tables_in_result):
                        rows = table.find_all('tr')
                        print(f"    Tabla {i+1}: {len(rows)} filas")
                        
                        # Mostrar primera fila como ejemplo
                        if rows:
                            first_row = rows[0]
                            cells = first_row.find_all(['td', 'th'])
                            print(f"      Primera fila: {[cell.get_text(strip=True) for cell in cells]}")
                            
                else:
                    print("❌ Div 'resultado' no encontrado después del clic")
                    
            except Exception as e:
                print(f"❌ Error con botón de búsqueda: {e}")
                
            # 9. Guardar HTML para análisis manual
            print(f"\n💾 Guardando HTML para análisis...")
            with open('debug_page.html', 'w', encoding='utf-8') as f:
                f.write(page_source_after if 'page_source_after' in locals() else page_source)
            print("✅ HTML guardado en 'debug_page.html'")
            
        except Exception as e:
            print(f"❌ Error durante el debug: {e}")
            
    def close(self):
        """Cierra el driver"""
        if self.driver:
            self.driver.quit()
            
    def run(self):
        """Ejecuta el scraper de debug"""
        try:
            print("🚀 Iniciando scraper de debug de CAFMadrid...")
            self.setup_driver()
            self.debug_page_structure()
            print("\n✅ Debug completado. Revisa 'debug_page.html' para análisis manual.")
        except Exception as e:
            print(f"❌ Error en la ejecución: {e}")
        finally:
            self.close()

def main():
    scraper = CAFMadridDebugScraper()
    scraper.run()

if __name__ == "__main__":
    main()
