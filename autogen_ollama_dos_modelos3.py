import asyncio
import subprocess
import sys
from pathlib import Path

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_agentchat.ui import Console
from autogen_ext.models.ollama import OllamaChatCompletionClient


OLLAMA_HOST = "http://localhost:11434"

MODELO_EXPLICADOR = "Eomer/gpt-3.5-turbo:latest"
MODELO_PROGRAMADOR = "deepseek-coder-v2:latest"


def crear_cliente(modelo: str):
    return OllamaChatCompletionClient(
        model=modelo,
        host=OLLAMA_HOST,
        model_info={
            "vision": False,
            "function_calling": False,
            "json_output": False,
            "structured_output": False,
            "family": "unknown",
        },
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
    codigo = codigo.strip()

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
    Usa pandas para evitar errores con saltos de línea literales.
    """
    import pandas as pd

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


async def obtener_respuesta_como_texto(agente: AssistantAgent, tarea: str) -> str:
    """
    Ejecuta un agente y devuelve solamente el texto generado.
    """
    resultado = await agente.run(task=tarea)

    textos = []

    for mensaje in resultado.messages:
        if isinstance(mensaje, TextMessage):
            textos.append(mensaje.content)

    return "\n\n".join(textos)


async def main():
    cliente_explicador = crear_cliente(MODELO_EXPLICADOR)
    cliente_programador = crear_cliente(MODELO_PROGRAMADOR)

    try:
        explicador = AssistantAgent(
            name="explicador",
            model_client=cliente_explicador,
            system_message=(
                "Sos un docente. Explicá el problema en español, "
                "con claridad y sin extenderte demasiado."
            ),
            model_client_stream=True,
        )

        programador = AssistantAgent(
            name="programador",
            model_client=cliente_programador,
            system_message=(
                "Sos un generador de código Python. "
                "Tu respuesta debe contener exclusivamente código Python ejecutable. "
                "No expliques nada. "
                "No repitas la consigna. "
                "No escribas títulos. "
                "No uses Markdown. "
                "No uses bloques ```python ni ```. "
                "No agregues texto antes ni después del código."
            ),
        )

        problema = """
Quiero leer un archivo CSV con Python, calcular el promedio de una columna
llamada 'edad' y mostrar el resultado por pantalla.

El archivo CSV se llamará datos.csv y estará en la misma carpeta que el script.
"""

        print()
        print("==============================")
        print("EXPLICACIÓN DEL PROBLEMA")
        print("==============================")
        print()

        await Console(explicador.run_stream(task=problema))

        print()
        print()
        print("==============================")
        print("GENERANDO CÓDIGO CON deepseek-coder-v2")
        print("==============================")
        print()

        tarea_codigo = """
import pandas as pd
from pathlib import Path

Generar únicamente un script Python válido.

Objetivo del script:
- Leer un archivo llamado datos.csv ubicado en la misma carpeta.
- Usar pandas.
- Verificar que el archivo exista.
- Verificar que exista una columna llamada edad.
- Convertir la columna edad a valores numéricos.
- Calcular el promedio de edad.
- Mostrar el promedio por pantalla.
- Manejar errores básicos con try/except.

Reglas obligatorias:
- La respuesta debe ser solamente código Python.
- La primera línea debe ser: import pandas as pd
- No escribir explicaciones.
- No repetir la consigna.
- No usar Markdown.
- No usar ```python.
- No usar ```.
"""

        codigo_generado = await obtener_respuesta_como_texto(
            programador,
            tarea_codigo,
        )

        guardar_codigo_generado(codigo_generado)

        print()
        print("==============================")
        print("CREANDO CSV DE PRUEBA")
        print("==============================")
        print()

        crear_csv_prueba()
        mostrar_csv_generado()
        probar_codigo_generado()

    finally:
        await cliente_explicador.close()
        await cliente_programador.close()


if __name__ == "__main__":
    asyncio.run(main())