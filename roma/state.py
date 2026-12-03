
from typing import TypedDict


class RomaState(TypedDict, total=False):
    """Estado compartilhado entre os nós do LangGraph."""

    # Entrada
    question: str
    strategy: str

    # Classificação e seleção
    complexity: str
    selected_model: str
    used_model: str

    # Resposta
    answer: str
    evaluation: str

    # Controle do fluxo
    revisions: int
    fallback_used: bool
    error: str

    # Métricas
    input_tokens: int
    output_tokens: int
    total_tokens: int
    elapsed_seconds: float
    api_calls: int

    # Histórico de execução
    execution_path: list[str]
    call_history: list[dict]
    warnings: list[str]
