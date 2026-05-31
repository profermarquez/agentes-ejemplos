import asyncio

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.ollama import OllamaChatCompletionClient


OLLAMA_HOST = "http://localhost:11434"

MODELO_GENERAL = "Eomer/gpt-3.5-turbo:latest"
MODELO_CODER = "deepseek-coder-v2:latest"


def crear_cliente_ollama(nombre_modelo: str):
    return OllamaChatCompletionClient(
        model=nombre_modelo,
        host=OLLAMA_HOST,
        model_info={
            "vision": False,
            "function_calling": False,
            "json_output": False,
            "structured_output": False,
            "family": "unknown",
        },
    )


async def main():
    cliente_general = crear_cliente_ollama(MODELO_GENERAL)
    cliente_coder = crear_cliente_ollama(MODELO_CODER)

    agente_general = AssistantAgent(
        name="general",
        model_client=cliente_general,
        system_message=(
            "Respondé en español. Explicá los conceptos de forma simple."
        ),
        model_client_stream=True,
    )

    agente_coder = AssistantAgent(
        name="coder",
        model_client=cliente_coder,
        system_message=(
            "Respondé en español. Priorizá ejemplos técnicos y código Python."
        ),
        model_client_stream=True,
    )

    pregunta = """
    Necesito entender qué es una API REST y cómo consumirla desde Python.
    """

    print("\n==============================")
    print("MODELO GENERAL")
    print("==============================\n")

    await Console(agente_general.run_stream(task=pregunta))

    print("\n\n==============================")
    print("MODELO CODER")
    print("==============================\n")

    await Console(agente_coder.run_stream(task=pregunta))

    await cliente_general.close()
    await cliente_coder.close()


if __name__ == "__main__":
    asyncio.run(main())