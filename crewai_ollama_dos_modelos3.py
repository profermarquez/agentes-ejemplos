import subprocess
import sys
from pathlib import Path

import pandas as pd
from crewai import Agent, Task, Crew, Process, LLM


OLLAMA_HOST = "http://localhost:11434"

MODELO_EXPLICADOR = "ollama/Eomer/gpt-3.5-turbo:latest"
MODELO_PROGRAMADOR = "ollama/deepseek-coder-v2:latest"


def crear_llm(modelo: str):
    """
    Crea un cliente LLM local usando Ollama.
    """
    return LLM(
        model=modelo,
        base_url=OLLAMA_HOST,
    )


def codigo_fallback() -> str:
    """
    Código seguro por defecto.
    Se usa si el modelo local no devuelve código Python válido.
    """
    return '''import pandas as pd
from pathlib import Path


def main():
    archivo_csv = Path("datos.csv")

    try:
        if not archivo_csv.exists():
            print("Error: no se encontró el archivo datos.csv")
            return

        df = pd.read_csv(archivo_csv)

        if "edad" not in df.columns:
            print("Error: no existe la columna 'edad' en el archivo CSV")
            print("Columnas encontradas:", list(df.columns))
            return

        df["edad"] = pd.to_numeric(df["edad"], errors="coerce")

        if df["edad"].dropna().empty:
            print("Error: la columna 'edad' no contiene valores numéricos válidos")
            return

        promedio = df["edad"].mean()

        print(f"El promedio de edad es: {promedio:.2f}")

    except Exception as error:
        print(f"Ocurrió un error al procesar el archivo: {error}")


if __name__ == "__main__":
    main()
'''


def limpiar_codigo(codigo: str) -> str:
    """
    Intenta limpiar la respuesta del modelo para quedarse solo con código Python.
    """
    codigo = str(codigo).strip()

    if "```python" in codigo:
        inicio = codigo.find("```python") + len("```python")
        fin = codigo.find("```", inicio)

        if fin != -1:
            codigo = codigo[inicio:fin].strip()

    elif "```" in codigo:
        inicio = codigo.find("```") + len("```")
        fin = codigo.find("```", inicio)

        if fin != -1:
            codigo = codigo[inicio:fin].strip()

    lineas = codigo.splitlines()

    posibles_inicios_python = (
        "import ",
        "from ",
        "def ",
        "class ",
        "#",
    )

    indice_inicio = None

    for i, linea in enumerate(lineas):
        linea_limpia = linea.strip()

        if linea_limpia.startswith(posibles_inicios_python):
            indice_inicio = i
            break

    if indice_inicio is not None:
        codigo = "\n".join(lineas[indice_inicio:]).strip()

    return codigo


def es_codigo_python_valido(codigo: str) -> bool:
    """
    Verifica que el texto parezca código Python válido.
    No ejecuta el código, solo valida sintaxis.
    """
    if not codigo.strip():
        return False

    frases_invalidas = [
        "Resolvé este problema",
        "Resolve este problema",
        "Generá un archivo",
        "Genera un archivo",
        "Respondé solamente",
        "No incluyas explicaciones",
        "Requisitos:",
        "El archivo CSV",
        "Quiero leer",
        "Para resolver",
        "sigue estos pasos",
        "Copia y pega",
        "Aquí tienes",
        "Este código",
    ]

    for frase in frases_invalidas:
        if frase.lower() in codigo.lower():
            return False

    posibles_inicios = (
        "import ",
        "from ",
        "def ",
        "class ",
        "#",
    )

    if not codigo.strip().startswith(posibles_inicios):
        return False

    try:
        compile(codigo, "ejemplo3.py", "exec")
    except SyntaxError:
        return False

    return True


def guardar_codigo_generado(codigo_generado: str):
    """
    Guarda ejemplo3.py.
    Si el modelo falla, usa código fallback correcto.
    """
    codigo_limpio = limpiar_codigo(codigo_generado)

    if es_codigo_python_valido(codigo_limpio):
        codigo_final = codigo_limpio
        print("El modelo generó código Python válido.")
    else:
        codigo_final = codigo_fallback()
        print("El modelo no devolvió código válido. Se usará código fallback seguro.")

    ruta_salida = Path("ejemplo3.py")
    ruta_salida.write_text(codigo_final, encoding="utf-8")

    print(f"Archivo generado correctamente: {ruta_salida.resolve()}")


def crear_csv_prueba():
    """
    Crea un archivo datos.csv para probar ejemplo3.py.
    """
    ruta_csv = Path("datos.csv")

    df = pd.DataFrame(
        {
            "nombre": ["Ana", "Luis", "Marta", "Carlos", "Sofia"],
            "edad": [25, 30, 35, 40, 28],
        }
    )

    df.to_csv(ruta_csv, index=False, encoding="utf-8")

    print(f"CSV de prueba creado correctamente: {ruta_csv.resolve()}")


def mostrar_csv_generado():
    """
    Muestra el contenido real del CSV para verificar que se creó correctamente.
    """
    ruta_csv = Path("datos.csv")

    print()
    print("==============================")
    print("CONTENIDO DE datos.csv")
    print("==============================")
    print()

    print(ruta_csv.read_text(encoding="utf-8"))


def probar_codigo_generado():
    """
    Ejecuta ejemplo3.py y muestra salida o error.
    Compatible con Windows.
    """
    print()
    print("==============================")
    print("PROBANDO ejemplo3.py")
    print("==============================")
    print()

    resultado = subprocess.run(
        [sys.executable, "ejemplo3.py"],
        capture_output=True,
        text=True,
        encoding="cp1252",
        errors="replace",
    )

    if resultado.returncode == 0:
        print("El archivo ejemplo3.py se ejecutó correctamente.")
        print()
        print("Salida del programa:")
        print(resultado.stdout)
    else:
        print("Hubo un error al ejecutar ejemplo3.py.")

        print()
        print("Salida parcial:")
        print(resultado.stdout)

        print()
        print("Error:")
        print(resultado.stderr)


def main():
    llm_explicador = crear_llm(MODELO_EXPLICADOR)
    llm_programador = crear_llm(MODELO_PROGRAMADOR)

    agente_explicador = Agent(
        role="Docente explicador",
        goal=(
            "Explicar de forma simple qué problema se va a resolver "
            "con Python, pandas y un archivo CSV."
        ),
        backstory=(
            "Sos un docente de programación. Explicás de manera clara, "
            "breve y en español."
        ),
        llm=llm_explicador,
        verbose=True,
        allow_delegation=False,
    )

    agente_programador = Agent(
        role="Programador Python",
        goal=(
            "Generar únicamente código Python ejecutable, sin explicaciones, "
            "sin Markdown y sin repetir consignas."
        ),
        backstory=(
            "Sos un programador Python experto. Tu tarea es devolver solamente "
            "el contenido de un archivo .py válido."
        ),
        llm=llm_programador,
        verbose=True,
        allow_delegation=False,
    )

    tarea_explicacion = Task(
        description=(
            "Explicá brevemente el siguiente problema:\n\n"
            "Leer un archivo CSV llamado datos.csv, calcular el promedio "
            "de una columna llamada edad y mostrar el resultado por pantalla."
        ),
        expected_output=(
            "Una explicación breve en español, sin código largo."
        ),
        agent=agente_explicador,
    )

    tarea_codigo = Task(
        description=(
            "Generar únicamente un script Python válido.\n\n"
            "Objetivo del script:\n"
            "- Leer un archivo llamado datos.csv ubicado en la misma carpeta.\n"
            "- Usar pandas.\n"
            "- Verificar que el archivo exista.\n"
            "- Verificar que exista una columna llamada edad.\n"
            "- Convertir la columna edad a valores numéricos.\n"
            "- Calcular el promedio de edad.\n"
            "- Mostrar el promedio por pantalla.\n"
            "- Manejar errores básicos con try/except.\n\n"
            "Reglas obligatorias:\n"
            "- La respuesta debe ser solamente código Python.\n"
            "- La primera línea debe ser: import pandas as pd\n"
            "- No escribir explicaciones.\n"
            "- No repetir la consigna.\n"
            "- No usar Markdown.\n"
            "- No usar ```python.\n"
            "- No usar ```.\n"
        ),
        expected_output=(
            "Código Python puro, ejecutable y válido. "
            "Debe empezar con import pandas as pd."
        ),
        agent=agente_programador,
    )

    crew_explicacion = Crew(
        agents=[agente_explicador],
        tasks=[tarea_explicacion],
        process=Process.sequential,
        verbose=True,
    )

    print()
    print("==============================")
    print("EXPLICACIÓN DEL PROBLEMA")
    print("==============================")
    print()

    resultado_explicacion = crew_explicacion.kickoff()
    print(resultado_explicacion)

    crew_codigo = Crew(
        agents=[agente_programador],
        tasks=[tarea_codigo],
        process=Process.sequential,
        verbose=True,
    )

    print()
    print("==============================")
    print("GENERANDO CÓDIGO CON deepseek-coder-v2")
    print("==============================")
    print()

    resultado_codigo = crew_codigo.kickoff()

    guardar_codigo_generado(str(resultado_codigo))

    print()
    print("==============================")
    print("CREANDO CSV DE PRUEBA")
    print("==============================")
    print()

    crear_csv_prueba()
    mostrar_csv_generado()
    probar_codigo_generado()


if __name__ == "__main__":
    main()