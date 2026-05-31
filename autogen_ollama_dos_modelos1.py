import asyncio

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.ollama import OllamaChatCompletionClient


OLLAMA_HOST = "http://localhost:11434"

MODELO_GENERAL = "Eomer/gpt-3.5-turbo:latest"
MODELO_CODER = "deepseek-coder-v2:latest"


async def main():
    # Cliente para modelo general
    modelo_general = OllamaChatCompletionClient(
        model=MODELO_GENERAL,
        host=OLLAMA_HOST,
        model_info={
            "vision": False,
            "function_calling": False,
            "json_output": False,
            "structured_output": False,
            "family": "unknown",
        },
    )

    # Cliente para modelo especializado en código
    modelo_coder = OllamaChatCompletionClient(
        model=MODELO_CODER,
        host=OLLAMA_HOST,
        model_info={
            "vision": False,
            "function_calling": False,
            "json_output": False,
            "structured_output": False,
            "family": "unknown",
        },
    )

    agente_general = AssistantAgent(
        name="agente_general",
        model_client=modelo_general,
        system_message=(
            "Sos un asistente general. Respondé en español, "
            "de forma clara, breve y sin inventar información."
        ),
        model_client_stream=True,
    )

    agente_coder = AssistantAgent(
        name="agente_coder",
        model_client=modelo_coder,
        system_message=(
            "Sos un asistente experto en Python. Respondé en español. "
            "Cuando corresponda, generá código claro, comentado y funcional."
        ),
        model_client_stream=True,
    )

    print("\n==============================")
    print("RESPUESTA DEL MODELO GENERAL")
    print("==============================\n")

    await Console(
        agente_general.run_stream(
            task="Explicame qué es un decorador en Python con un ejemplo sencillo."
        )
    )

    print("\n\n==============================")
    print("RESPUESTA DEL MODELO CODER")
    print("==============================\n")

    await Console(
        agente_coder.run_stream(
            task=(
                "Escribí una función en Python que reciba una lista de números "
                "y devuelva el promedio. Debe manejar el caso de lista vacía."
            )
        )
    )

    await modelo_general.close()
    await modelo_coder.close()


if __name__ == "__main__":
    asyncio.run(main())