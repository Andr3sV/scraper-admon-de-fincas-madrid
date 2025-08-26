#!/usr/bin/env python3
"""
Script para extraer nombres de correos electrónicos y crear columna name
"""

import pandas as pd
import re

def extract_name_from_email(email):
    """Extrae un nombre de persona o empresa de un correo electrónico"""
    
    if pd.isna(email) or email == '':
        return ''
    
    email_str = str(email).lower().strip()
    
    # Patrones para detectar nombres de personas
    person_patterns = [
        # nombre.apellido@dominio.com
        r'^([a-záéíóúñ]+)\.([a-záéíóúñ]+)@',
        # nombre_apellido@dominio.com
        r'^([a-záéíóúñ]+)_([a-záéíóúñ]+)@',
        # nombre@dominio.com (nombres simples)
        r'^([a-záéíóúñ]{3,15})@',
        # nombre.apellido@dominio.com
        r'^([a-záéíóúñ]+)\.([a-záéíóúñ]+)@',
        # nombreapellido@dominio.com
        r'^([a-záéíóúñ]+)([a-záéíóúñ]+)@',
    ]
    
    # Patrones para detectar nombres de empresas
    company_patterns = [
        # empresa@dominio.com
        r'^([a-záéíóúñ]+)@',
        # info@empresa.com
        r'info@([a-záéíóúñ]+)',
        # admin@empresa.com
        r'admin@([a-záéíóúñ]+)',
        # contabilidad@empresa.com
        r'contabilidad@([a-záéíóúñ]+)',
        # general@empresa.com
        r'general@([a-záéíóúñ]+)',
    ]
    
    # Primero intentar extraer nombres de personas
    for pattern in person_patterns:
        match = re.search(pattern, email_str)
        if match:
            if len(match.groups()) == 2:
                # nombre.apellido o nombre_apellido
                name = match.group(1).title() + ' ' + match.group(2).title()
                return name
            elif len(match.groups()) == 1:
                # nombre simple
                name = match.group(1).title()
                return name
    
    # Si no se encontró nombre de persona, buscar nombre de empresa
    for pattern in company_patterns:
        match = re.search(pattern, email_str)
        if match:
            company = match.group(1).title()
            # Limpiar nombres de empresa comunes
            if company not in ['Info', 'Admin', 'Contabilidad', 'General']:
                return company
    
    # Si no se encontró nada, intentar extraer del dominio
    domain_match = re.search(r'@([a-záéíóúñ]+)', email_str)
    if domain_match:
        domain = domain_match.group(1)
        # Filtrar dominios genéricos
        if domain not in ['gmail', 'hotmail', 'yahoo', 'outlook', 'live']:
            return domain.title()
    
    return ''

def process_fincas_csv():
    """Procesa el CSV de fincas y extrae nombres de correos electrónicos"""
    
    print("📖 Procesando archivo CSV de Fincas...")
    
    try:
        # Leer el CSV
        df = pd.read_csv('Base de Datos Fincas - Fran - Sheet1.csv')
        print(f"✅ CSV leído correctamente. Total de registros: {len(df)}")
        
        # Verificar que existe la columna CORREO ELECTRÓNICO
        if 'CORREO ELECTRÓNICO' not in df.columns:
            print("❌ No se encontró la columna 'CORREO ELECTRÓNICO'")
            return None
        
        # Crear la nueva columna 'name'
        print("🔧 Extrayendo nombres de correos electrónicos...")
        df['name'] = df['CORREO ELECTRÓNICO'].apply(extract_name_from_email)
        
        # Mostrar estadísticas
        print(f"\n📊 ESTADÍSTICAS DE EXTRACCIÓN:")
        print(f"  Total de registros: {len(df)}")
        print(f"  Con nombres extraídos: {len(df[df['name'] != ''])}")
        print(f"  Sin nombres extraídos: {len(df[df['name'] == ''])}")
        
        # Mostrar algunos ejemplos de nombres extraídos
        print(f"\n👤 EJEMPLOS DE NOMBRES EXTRAÍDOS:")
        examples = df[df['name'] != ''][['CORREO ELECTRÓNICO', 'name']].head(15)
        for i, (email, name) in enumerate(zip(examples['CORREO ELECTRÓNICO'], examples['name']), 1):
            print(f"  {i}. {email} → {name}")
        
        # Mostrar algunos ejemplos de correos sin nombres extraídos
        print(f"\n❌ EJEMPLOS SIN NOMBRES EXTRAÍDOS:")
        no_names = df[df['name'] == ''][['CORREO ELECTRÓNICO']].head(10)
        for i, email in enumerate(no_names['CORREO ELECTRÓNICO'], 1):
            print(f"  {i}. {email}")
        
        # Guardar el CSV modificado
        output_filename = 'Base de Datos Fincas - Fran - Sheet1_con_nombres.csv'
        print(f"\n💾 Guardando CSV modificado como '{output_filename}'...")
        
        df.to_csv(output_filename, index=False, encoding='utf-8-sig')
        print(f"✅ CSV guardado exitosamente en '{output_filename}'")
        
        # Mostrar información del archivo
        import os
        file_size = os.path.getsize(output_filename)
        print(f"📁 Tamaño del archivo: {file_size / 1024:.1f} KB")
        
        # Verificar que se guardó correctamente
        print(f"\n🔍 Verificando archivo guardado...")
        df_check = pd.read_csv(output_filename)
        print(f"✅ Verificación exitosa. Registros en archivo: {len(df_check)}")
        
        print(f"\n🎉 ¡Proceso completado exitosamente!")
        print(f"👤 Se han extraído nombres de {len(df[df['name'] != ''])} correos electrónicos")
        print(f"📁 Archivo original: Base de Datos Fincas - Fran - Sheet1.csv")
        print(f"📁 Archivo modificado: {output_filename}")
        
        return df
        
    except Exception as e:
        print(f"❌ Error procesando el CSV: {e}")
        return None

if __name__ == "__main__":
    process_fincas_csv()
