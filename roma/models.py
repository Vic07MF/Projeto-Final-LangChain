
from functools import lru_cache
from time import perf_counter

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

from roma.config import (
    GOOGLE_API_KEY,
    FAST_MODEL,
    ADVANCED_MODEL,
)


@lru_cache(maxsize=4)
def get_model(model_name):
    """Cria e reutiliza uma instância do modelo."""

    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=GOOGLE_API_KEY,
        max_retries=0,
        timeout=30,
    )


def execute_chain(prompt, variables, model_name):
    """Executa uma chain e coleta métricas reais."""

    model = get_model(model_name)

    # LangChain Expression Language (LCEL)
    chain = prompt | model

    start = perf_counter()

    response = chain.invoke(variables)

    elapsed = perf_counter() - start

    # Converte a resposta em texto simples
    text = StrOutputParser().invoke(response)

    usage = response.usage_metadata or {}

    return {
        "text": text,
        "model": model_name,
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "total_tokens": usage.get("total_tokens", 0),
        "elapsed_seconds": round(elapsed, 3),
    }


def get_fast_model():
    """Retorna o identificador do modelo leve."""

    return FAST_MODEL


def get_advanced_model():
    """Retorna o identificador do modelo avançado."""

    return ADVANCED_MODEL
