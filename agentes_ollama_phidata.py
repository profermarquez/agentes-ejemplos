from phi.agent import Agent
from phi.model.ollama import Ollama


# Agente general: usa el modelo Eomer/gpt-3.5-turbo local en Ollama
agente_general = Agent(
    name="Agente General",
    model=Ollama(
        id="Eomer/gpt-3.5-turbo:latest",
        host="http://localhost:11434"
    ),
    instructions=[
        "Respondé en español.",
        "Explicá de forma clara y breve.",
        "No inventes información."
    ],
    markdown=True,
)


# Agente programador: usa deepseek-coder-v2 local en Ollama
agente_codigo = Agent(
    name="Agente Programador",
    model=Ollama(
        id="deepseek-coder-v2:latest",
        host="http://localhost:11434"
    ),
    instructions=[
        "Respondé en español.",
        "Especializate en programación Python.",
        "Mostrá código claro, comentado y funcional."
    ],
    markdown=True,
)


def main():
    print("\n=== Respuesta del modelo general ===\n")
    agente_general.print_response(
        "Explicame qué es un decorador en Python con un ejemplo sencillo.",
        stream=True
    )

    print("\n\n=== Respuesta del modelo de código ===\n")
    agente_codigo.print_response(
        "Escribime una función en Python que reciba una lista de números y devuelva el promedio, manejando lista vacía.",
        stream=True
    )


if __name__ == "__main__":
    main()