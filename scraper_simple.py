#!/usr/bin/env python3
"""
Scraper simple para extraer datos de administradores colegiados del CAFMadrid
Usa solo requests y BeautifulSoup (más ligero que Selenium)
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import json

class CAFMadridSimpleScraper:
    def __init__(self):
        self.url = "https://cafmadrid.es/su-administrador-esta-colegiado/"
        self.search_url = "https://cafmadrid.es/wp-admin/admin-ajax.php"
        self.session = requests.Session()
        self.data = []
        
        # Headers para simular un navegador real
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
    def get_initial_page(self):
        """Obtiene la página inicial para obtener cookies y tokens"""
        try:
            print("Obteniendo página inicial...")
            response = self.session.get(self.url, headers=self.headers)
            response.raise_for_status()
            
            # Parsear la página para buscar formularios o tokens
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Buscar si hay algún formulario de búsqueda
            search_form = soup.find('form')
            if search_form:
                print("Formulario encontrado")
                return soup
            else:
                print("No se encontró formulario, intentando búsqueda directa...")
                return self.try_direct_search()
                
        except Exception as e:
            print(f"Error obteniendo página inicial: {e}")
            return None
            
    def try_direct_search(self):
        """Intenta hacer una búsqueda directa sin parámetros"""
        try:
            # Intentar hacer una búsqueda POST al endpoint de AJAX
            search_data = {
                'action': 'buscar_administradores',
                'nombre': '',
                'apellido1': '',
                'apellido2': '',
                'num_colegiado': '',
                'codigo_postal': '',
                'poblacion': '',
                'provincia': ''
            }
            
            print("Intentando búsqueda directa...")
            response = self.session.post(self.search_url, data=search_data, headers=self.headers)
            
            if response.status_code == 200:
                try:
                    # Intentar parsear como JSON
                    data = response.json()
                    if data and isinstance(data, list):
                        print(f"Búsqueda exitosa, se encontraron {len(data)} registros")
                        return self.parse_json_results(data)
                except:
                    # Si no es JSON, parsear como HTML
                    soup = BeautifulSoup(response.text, 'html.parser')
                    return self.parse_html_results(soup)
                    
            return None
            
        except Exception as e:
            print(f"Error en búsqueda directa: {e}")
            return None
            
    def parse_json_results(self, data):
        """Parsea resultados en formato JSON"""
        for item in data:
            try:
                self.data.append({
                    'Nombre': item.get('nombre', ''),
                    'Nº Colegiado': item.get('num_colegiado', ''),
                    'Dirección': item.get('direccion', ''),
                    'Código Postal': item.get('codigo_postal', ''),
                    'Población': item.get('poblacion', ''),
                    'Provincia': item.get('provincia', ''),
                    'Teléfono': item.get('telefono', '')
                })
            except Exception as e:
                print(f"Error procesando item JSON: {e}")
                continue
                
        print(f"Se extrajeron {len(self.data)} registros del JSON")
        
    def parse_html_results(self, soup):
        """Parsea resultados en formato HTML"""
        # Buscar tabla de resultados
        table = soup.find('table')
        if not table:
            print("No se encontró tabla de resultados")
            return
            
        rows = table.find_all('tr')
        
        for row in rows:
            # Saltar encabezados
            if row.find('th'):
                continue
                
            cells = row.find_all('td')
            if len(cells) >= 6:
                try:
                    self.data.append({
                        'Nombre': cells[0].get_text(strip=True) if len(cells) > 0 else "",
                        'Nº Colegiado': cells[1].get_text(strip=True) if len(cells) > 1 else "",
                        'Dirección': cells[2].get_text(strip=True) if len(cells) > 2 else "",
                        'Código Postal': cells[3].get_text(strip=True) if len(cells) > 3 else "",
                        'Población': cells[4].get_text(strip=True) if len(cells) > 4 else "",
                        'Provincia': cells[5].get_text(strip=True) if len(cells) > 5 else "",
                        'Teléfono': cells[6].get_text(strip=True) if len(cells) > 6 else ""
                    })
                except Exception as e:
                    print(f"Error procesando fila HTML: {e}")
                    continue
                    
        print(f"Se extrajeron {len(self.data)} registros del HTML")
        
    def save_to_csv(self, filename="administradores_colegiados_simple.csv"):
        """Guarda los datos en un archivo CSV"""
        if self.data:
            df = pd.DataFrame(self.data)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"Datos guardados en {filename}")
        else:
            print("No hay datos para guardar")
            
    def run(self):
        """Ejecuta el scraper"""
        try:
            print("Iniciando scraper simple de CAFMadrid...")
            result = self.get_initial_page()
            
            if result is not None:
                self.save_to_csv()
                print("¡Scraping completado exitosamente!")
            else:
                print("No se pudieron extraer datos. Probando con Selenium...")
                print("Ejecuta: python scraper_cafmadrid.py")
                
        except Exception as e:
            print(f"Error en la ejecución: {e}")

def main():
    scraper = CAFMadridSimpleScraper()
    scraper.run()

if __name__ == "__main__":
    main()
