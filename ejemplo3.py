import pandas as pd
try:
    # Leer el archivo datos.csv
    df = pd.read_csv('datos.csv')
    
    # Verificar que exista una columna llamada 'edad'
    if 'edad' not in df.columns:
        raise ValueError("El archivo no contiene la columna 'edad'.")
    
    # Convertir la columna edad a valores numéricos
    df['edad'] = pd.to_numeric(df['edad'], errors='coerce')
    
    # Calcular el promedio de edad
    promedio_edad = df['edad'].mean()
    
    # Mostrar el promedio por pantalla
    print(promedio_edad)
except FileNotFoundError:
    print("El archivo 'datos.csv' no fue encontrado.")
except ValueError as e:
    print(e)