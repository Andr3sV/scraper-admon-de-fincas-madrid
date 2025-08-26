#!/usr/bin/env python3
"""
Script para analizar el CSV de Fincas y extraer nombres de correos electrónicos
"""

import pandas as pd
import re

def analyze_fincas_csv():
    """Analiza el CSV de fincas y extrae nombres de correos electrónicos"""
    
    print("📖 Analizando archivo CSV de Fincas...")
    
    try:
        # Leer el CSV
        df = pd.read_csv('Base de Datos Fincas - Fran - Sheet1.csv')
        print(f"✅ CSV leído correctamente. Total de registros: {len(df)}")
        print(f"📋 Columnas disponibles: {list(df.columns)}")
        
        # Mostrar las primeras filas
        print(f"\n📊 PRIMERAS 5 FILAS:")
        print(df.head())
        
        # Verificar si existe la columna CORREO ELECTRÓNICO
        if 'CORREO ELECTRÓNICO' in df.columns:
            print(f"\n📧 COLUMNA CORREO ELECTRÓNICO ENCONTRADA")
            print(f"📊 Total de correos: {len(df['CORREO ELECTRÓNICO'])}")
            print(f"📊 Correos no vacíos: {len(df[df['CORREO ELECTRÓNICO'].notna() & (df['CORREO ELECTRÓNICO'] != '')])}")
            
            # Mostrar algunos ejemplos de correos
            emails = df[df['CORREO ELECTRÓNICO'].notna() & (df['CORREO ELECTRÓNICO'] != '')]['CORREO ELECTRÓNICO']
            print(f"\n📧 EJEMPLOS DE CORREOS ELECTRÓNICOS:")
            for i, email in enumerate(emails.head(10), 1):
                print(f"  {i}. {email}")
                
        else:
            print("❌ No se encontró la columna 'CORREO ELECTRÓNICO'")
            # Buscar columnas que contengan "CORREO" o "EMAIL"
            email_columns = [col for col in df.columns if 'CORREO' in col.upper() or 'EMAIL' in col.upper()]
            if email_columns:
                print(f"💡 Columnas relacionadas con correo: {email_columns}")
            else:
                print("💡 No se encontraron columnas relacionadas con correo electrónico")
        
        # Mostrar información de la columna NOMBRE TITULAR
        if 'NOMBRE TITULAR' in df.columns:
            print(f"\n🏠 COLUMNA NOMBRE TITULAR:")
            print(f"📊 Total de registros: {len(df['NOMBRE TITULAR'])}")
            print(f"📊 No vacíos: {len(df[df['NOMBRE TITULAR'].notna() & (df['NOMBRE TITULAR'] != '')])}")
            
            # Mostrar algunos ejemplos
            names = df[df['NOMBRE TITULAR'].notna() & (df['NOMBRE TITULAR'] != '')]['NOMBRE TITULAR']
            print(f"\n🏠 EJEMPLOS DE NOMBRE TITULAR:")
            for i, name in enumerate(names.head(10), 1):
                print(f"  {i}. {name}")
        
    except Exception as e:
        print(f"❌ Error analizando el CSV: {e}")
        return None
    
    return df

if __name__ == "__main__":
    analyze_fincas_csv()
