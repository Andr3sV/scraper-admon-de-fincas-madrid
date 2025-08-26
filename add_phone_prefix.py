#!/usr/bin/env python3
"""
Script para añadir el prefijo +34 a todos los números de teléfono en el CSV existente
"""

import pandas as pd
import re

def add_phone_prefix():
    """Añade el prefijo +34 a todos los números de teléfono en el CSV"""
    
    # Leer el CSV existente
    print("📖 Leyendo archivo CSV existente...")
    try:
        df = pd.read_csv('administradores_colegiados_corregido.csv')
        print(f"✅ CSV leído correctamente. Total de registros: {len(df)}")
    except FileNotFoundError:
        print("❌ No se encontró el archivo 'administradores_colegiados_corregido.csv'")
        print("💡 Asegúrate de que el archivo existe en el directorio actual")
        return
    except Exception as e:
        print(f"❌ Error leyendo el CSV: {e}")
        return
    
    # Verificar que existe la columna Teléfono
    if 'Teléfono' not in df.columns:
        print("❌ No se encontró la columna 'Teléfono' en el CSV")
        print(f"📋 Columnas disponibles: {list(df.columns)}")
        return
    
    # Mostrar estadísticas antes de la modificación
    print(f"\n📊 ESTADÍSTICAS ANTES DE LA MODIFICACIÓN:")
    print(f"  Total de registros: {len(df)}")
    print(f"  Con teléfono: {len(df[df['Teléfono'] != ''])}")
    
    # Mostrar algunos ejemplos de teléfonos antes de la modificación
    print(f"\n📱 EJEMPLOS DE TELÉFONOS ANTES:")
    phone_examples = df[df['Teléfono'] != '']['Teléfono'].head(10).tolist()
    for i, phone in enumerate(phone_examples, 1):
        print(f"  {i}. {phone}")
    
    # Función para añadir prefijo +34
    def add_prefix(phone):
        if pd.isna(phone) or phone == '' or phone == '0':
            return phone
        
        phone_str = str(phone)
        
        # Si ya tiene prefijo +34, no hacer nada
        if phone_str.startswith('+34'):
            return phone_str
        
        # Si empieza con 34, añadir +
        if phone_str.startswith('34'):
            return '+' + phone_str
        
        # Si es solo números, añadir +34
        if phone_str.isdigit():
            return '+34' + phone_str
        
        # Si tiene otros caracteres, intentar limpiar y añadir prefijo
        clean_phone = re.sub(r'[^\d]', '', phone_str)
        if clean_phone.isdigit():
            return '+34' + clean_phone
        
        return phone_str
    
    # Aplicar la función a la columna Teléfono
    print(f"\n🔧 Añadiendo prefijo +34 a los números de teléfono...")
    df['Teléfono'] = df['Teléfono'].apply(add_prefix)
    
    # Mostrar estadísticas después de la modificación
    print(f"\n📊 ESTADÍSTICAS DESPUÉS DE LA MODIFICACIÓN:")
    print(f"  Total de registros: {len(df)}")
    print(f"  Con teléfono: {len(df[df['Teléfono'] != ''])}")
    
    # Mostrar algunos ejemplos de teléfonos después de la modificación
    print(f"\n📱 EJEMPLOS DE TELÉFONOS DESPUÉS:")
    phone_examples_after = df[df['Teléfono'] != '']['Teléfono'].head(10).tolist()
    for i, phone in enumerate(phone_examples_after, 1):
        print(f"  {i}. {phone}")
    
    # Guardar el CSV modificado
    output_filename = 'administradores_colegiados_con_prefijo.csv'
    print(f"\n💾 Guardando CSV modificado como '{output_filename}'...")
    
    try:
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
        
    except Exception as e:
        print(f"❌ Error guardando el CSV: {e}")
        return
    
    print(f"\n🎉 ¡Proceso completado exitosamente!")
    print(f"📱 Se han añadido prefijos +34 a todos los números de teléfono")
    print(f"📁 Archivo original: administradores_colegiados_corregido.csv")
    print(f"📁 Archivo modificado: {output_filename}")

if __name__ == "__main__":
    add_phone_prefix()
