
from langgraph.graph import StateGraph, START, END

from roma.config import MAX_REVISIONS
from roma.state import RomaState

from roma.nodes import (
    classify_task,
    generate_fast,
    generate_advanced,
    fallback,
    evaluate_answer,
    revise_answer,
    finalize,
)


def route_model(state: RomaState):
    """Define qual modelo será utilizado."""

    if state.get("complexity") == "COMPLEXA":
        return "advanced"

    return "fast"


def route_generation(state: RomaState):
    """Decide se a geração foi bem-sucedida."""

    if state.get("error"):
        if not state.get("fallback_used", False):
            return "fallback"

        return "finish"

    return "evaluate"


def route_evaluation(state: RomaState):
    """Decide se a resposta precisa ser revisada."""

    needs_revision = state.get("evaluation") == "REVISAR"

    revisions = state.get("revisions", 0)

    if needs_revision and revisions < MAX_REVISIONS:
        return "revise"

    return "finish"


def build_graph():
    """Constrói e compila o grafo do ROMA."""

    workflow = StateGraph(RomaState)

    # Adiciona os nós
    workflow.add_node("classify_task", classify_task)
    workflow.add_node("generate_fast", generate_fast)
    workflow.add_node("generate_advanced", generate_advanced)
    workflow.add_node("fallback", fallback)
    workflow.add_node("evaluate_answer", evaluate_answer)
    workflow.add_node("revise_answer", revise_answer)
    workflow.add_node("finalize", finalize)

    # Define o ponto inicial
    workflow.add_edge(START, "classify_task")

    # Seleção condicional do modelo
    workflow.add_conditional_edges(
        "classify_task",
        route_model,
        {
            "fast": "generate_fast",
            "advanced": "generate_advanced",
        },
    )

    # Verifica sucesso ou falha na geração
    for node in (
        "generate_fast",
        "generate_advanced",
    ):
        workflow.add_conditional_edges(
            node,
            route_generation,
            {
                "fallback": "fallback",
                "evaluate": "evaluate_answer",
                "finish": "finalize",
            },
        )

    workflow.add_conditional_edges(
        "fallback",
        lambda state: (
            "finish" if state.get("error") else "evaluate"
        ),
        {
            "evaluate": "evaluate_answer",
            "finish": "finalize",
        },
    )

    # Avaliação e revisão
    workflow.add_conditional_edges(
        "evaluate_answer",
        route_evaluation,
        {
            "revise": "revise_answer",
            "finish": "finalize",
        },
    )

    # Ciclo de revisão
    workflow.add_edge(
        "revise_answer",
        "evaluate_answer",
    )

    # Encerramento
    workflow.add_edge("finalize", END)

    return workflow.compile()


graph = build_graph()


def run_roma(question, strategy="automatic"):
    """Executa o fluxo completo do ROMA."""

    if not question.strip():
        raise ValueError("A pergunta não pode estar vazia.")

    if strategy not in ("automatic", "fast", "detailed"):
        raise ValueError("Estratégia inválida.")

    initial_state = {
        "question": question,
        "strategy": strategy,
        "revisions": 0,
        "fallback_used": False,
        "error": "",
        "answer": "",
        "evaluation": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "elapsed_seconds": 0.0,
        "api_calls": 0,
        "execution_path": [],
        "call_history": [],
        "warnings": [],
    }

    return graph.invoke(
        initial_state,
        config={"recursion_limit": 15},
    )
