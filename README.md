# Scraper CAFMadrid - Administradores Colegiados

Este proyecto contiene scripts para extraer automáticamente la información de todos los administradores colegiados del Colegio Profesional de Administradores de Fincas de Madrid (CAFMadrid).

## Datos Extraídos

- **Nombre**: Nombre completo del administrador
- **Nº Colegiado**: Número de colegiado
- **Dirección**: Dirección física
- **Código Postal**: Código postal
- **Población**: Ciudad o localidad
- **Provincia**: Provincia
- **Teléfono**: Número de contacto

## Archivos del Proyecto

- `scraper_cafmadrid.py` - Scraper principal usando Selenium (más robusto)
- `scraper_simple.py` - Scraper alternativo usando solo requests (más ligero)
- `requirements.txt` - Dependencias necesarias
- `README.md` - Este archivo

## Instalación

1. **Clonar el repositorio:**
```bash
git clone <tu-repositorio>
cd scraper-admon-de-fincas-madrid
```

2. **Crear entorno virtual (recomendado):**
```bash
python3 -m venv venv
source venv/bin/activate  # En macOS/Linux
# o
venv\Scripts\activate  # En Windows
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

## Uso

### Opción 1: Scraper con Selenium (Recomendado)

```bash
python scraper_cafmadrid.py
```

**Ventajas:**
- Más robusto y confiable
- Maneja JavaScript y contenido dinámico
- Simula un navegador real

**Requisitos:**
- Chrome instalado
- ChromeDriver se descarga automáticamente

### Opción 2: Scraper Simple

```bash
python scraper_simple.py
```

**Ventajas:**
- Más ligero y rápido
- No requiere Chrome
- Menos dependencias

**Desventajas:**
- Puede fallar si la página usa JavaScript complejo
- Menos confiable para sitios dinámicos

## Resultados

Los datos se guardan automáticamente en un archivo CSV:
- `administradores_colegiados.csv` (Selenium)
- `administradores_colegiados_simple.csv` (Simple)

## Estructura del CSV

```csv
Nombre,Nº Colegiado,Dirección,Código Postal,Población,Provincia,Teléfono
Juan Pérez García,12345,Calle Mayor 1,28001,Madrid,Madrid,915123456
María López Fernández,12346,Avenida Gran Vía 10,28013,Madrid,Madrid,915654321
...
```

## Solución de Problemas

### Error de ChromeDriver
Si tienes problemas con ChromeDriver:
```bash
# Limpiar cache
pip uninstall webdriver-manager
pip install webdriver-manager --force-reinstall
```

### Error de permisos
```bash
chmod +x scraper_cafmadrid.py
chmod +x scraper_simple.py
```

### Dependencias faltantes
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## Notas Importantes

- **Respeto a la web**: El scraper incluye delays para no sobrecargar el servidor
- **Uso responsable**: Los datos extraídos son para uso personal/educativo
- **Cumplimiento legal**: Verifica que tu uso cumpla con los términos del sitio web

## Licencia

Este proyecto es para uso educativo y personal. Respeta los términos de uso del sitio web objetivo.

## Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request