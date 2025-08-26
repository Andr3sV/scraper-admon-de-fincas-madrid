#!/usr/bin/env python3
"""
Script para verificar la estructura del CSV y mostrar la columna name correctamente
"""

import pandas as pd

def verify_csv():
    """Verifica la estructura del CSV y muestra la columna name"""
    
    print("🔍 Verificando estructura del CSV...")
    
    try:
        # Leer el CSV
        df = pd.read_csv('Base de Datos Fincas - Fran - Sheet1_con_nombres_mejorado.csv')
        print(f"✅ CSV leído correctamente. Total de registros: {len(df)}")
        print(f"📋 Columnas disponibles: {list(df.columns)}")
        
        # Verificar que existe la columna name
        if 'name' in df.columns:
            print(f"\n✅ COLUMNA 'name' ENCONTRADA")
            print(f"📊 Total de registros: {len(df)}")
            print(f"📊 Con nombres extraídos: {len(df[df['name'] != ''])}")
            print(f"📊 Sin nombres extraídos: {len(df[df['name'] == ''])}")
            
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
                
        else:
            print("❌ No se encontró la columna 'name'")
            
        # Mostrar las primeras filas para verificar la estructura
        print(f"\n📊 PRIMERAS 5 FILAS (columnas relevantes):")
        relevant_cols = ['NOMBRE TITULAR', 'CORREO ELECTRÓNICO', 'name']
        available_cols = [col for col in relevant_cols if col in df.columns]
        print(df[available_cols].head())
        
        return df
        
    except Exception as e:
        print(f"❌ Error verificando el CSV: {e}")
        return None

if __name__ == "__main__":
    verify_csv()
