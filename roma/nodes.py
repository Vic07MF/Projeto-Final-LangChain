
from roma.state import RomaState

from roma.config import MAX_REVISIONS

from roma.models import (
    execute_chain,
    get_fast_model,
    get_advanced_model,
)

from roma.prompts import (
    CLASSIFICATION_PROMPT,
    GENERATION_PROMPT,
    EVALUATION_PROMPT,
    REVISION_PROMPT,
)


def register_step(state, step):
    """Registra um nó no histórico de execução."""

    return {
        "execution_path": [
            *state.get("execution_path", []),
            step,
        ]
    }


def register_metrics(state, result, operation):
    """Acumula as métricas das chamadas bem-sucedidas."""

    return {
        "input_tokens": (
            state.get("input_tokens", 0)
            + result["input_tokens"]
        ),
        "output_tokens": (
            state.get("output_tokens", 0)
            + result["output_tokens"]
        ),
        "total_tokens": (
            state.get("total_tokens", 0)
            + result["total_tokens"]
        ),
        "elapsed_seconds": (
            state.get("elapsed_seconds", 0)
            + result["elapsed_seconds"]
        ),
        "api_calls": state.get("api_calls", 0) + 1,
        "call_history": [
            *state.get("call_history", []),
            {
                "operation": operation,
                "model": result["model"],
                "tokens": result["total_tokens"],
                "seconds": result["elapsed_seconds"],
                "status": "success",
            },
        ],
    }


def register_failure(state, model, operation, error):
    """Registra uma tentativa de chamada que falhou."""

    return {
        "api_calls": state.get("api_calls", 0) + 1,
        "call_history": [
            *state.get("call_history", []),
            {
                "operation": operation,
                "model": model,
                "status": "error",
                "error": str(error),
            },
        ],
    }


def classify_task(state: RomaState):
    """Classifica a tarefa ou respeita a escolha manual."""

    updates = register_step(state, "classify_task")

    strategy = state.get("strategy", "automatic")

    if strategy == "fast":
        return {
            **updates,
            "complexity": "SIMPLES",
        }

    if strategy == "detailed":
        return {
            **updates,
            "complexity": "COMPLEXA",
        }

    model = get_fast_model()

    try:
        result = execute_chain(
            CLASSIFICATION_PROMPT,
            {"question": state["question"]},
            model,
        )

        classification = result["text"].strip().upper()

        if classification not in ("SIMPLES", "COMPLEXA"):
            classification = "COMPLEXA"

        return {
            **updates,
            **register_metrics(
                state, result, "classification"
            ),
            "complexity": classification,
        }

    except Exception as error:
        return {
            **updates,
            **register_failure(
                state, model, "classification", error
            ),
            "complexity": "SIMPLES",
            "warnings": [
                *state.get("warnings", []),
                "Classificação indisponível. "
                "Modelo leve selecionado como padrão.",
            ],
        }


def generate_answer(state, model, step):
    """Executa a geração utilizando o modelo selecionado."""

    updates = register_step(state, step)

    try:
        result = execute_chain(
            GENERATION_PROMPT,
            {"question": state["question"]},
            model,
        )

        if not result["text"].strip():
            raise ValueError("O modelo retornou uma resposta vazia.")

        return {
            **updates,
            **register_metrics(
                state, result, "generation"
            ),
            "selected_model": model,
            "used_model": model,
            "answer": result["text"],
            "error": "",
        }

    except Exception as error:
        return {
            **updates,
            **register_failure(
                state, model, "generation", error
            ),
            "selected_model": model,
            "error": str(error),
        }


def generate_fast(state: RomaState):
    """Gera uma resposta utilizando o modelo leve."""

    return generate_answer(
        state,
        get_fast_model(),
        "generate_fast",
    )


def generate_advanced(state: RomaState):
    """Gera uma resposta utilizando o modelo avançado."""

    return generate_answer(
        state,
        get_advanced_model(),
        "generate_advanced",
    )


def fallback(state: RomaState):
    """Tenta utilizar um modelo alternativo após uma falha."""

    failed_model = state.get("selected_model")

    alternative = (
        get_fast_model()
        if failed_model == get_advanced_model()
        else get_advanced_model()
    )

    if alternative == failed_model:
        return {
            **register_step(state, "fallback"),
            "fallback_used": True,
            "error": "Nenhum modelo alternativo configurado.",
        }

    result = generate_answer(
        state,
        alternative,
        "fallback",
    )

    return {
        **result,
        "fallback_used": True,
        "selected_model": failed_model,
        "warnings": [
            *state.get("warnings", []),
            f"Falha em {failed_model}. "
            f"Alternativa utilizada: {alternative}.",
        ],
    }


def evaluate_answer(state: RomaState):
    """Avalia clareza, relevância e coerência da resposta."""

    updates = register_step(state, "evaluate_answer")

    model = get_fast_model()

    try:
        result = execute_chain(
            EVALUATION_PROMPT,
            {
                "question": state["question"],
                "answer": state["answer"],
            },
            model,
        )

        evaluation = result["text"].strip().upper()

        if evaluation not in ("APROVADA", "REVISAR"):
            evaluation = "INCONCLUSIVA"

        return {
            **updates,
            **register_metrics(
                state, result, "evaluation"
            ),
            "evaluation": evaluation,
        }

    except Exception as error:
        return {
            **updates,
            **register_failure(
                state, model, "evaluation", error
            ),
            "evaluation": "INDISPONÍVEL",
            "warnings": [
                *state.get("warnings", []),
                "Não foi possível avaliar a resposta.",
            ],
        }


def revise_answer(state: RomaState):
    """Reformula a resposta sem ultrapassar o limite."""

    updates = register_step(state, "revise_answer")

    revisions = state.get("revisions", 0)

    if revisions >= MAX_REVISIONS:
        return updates

    model = state.get("used_model") or get_fast_model()

    try:
        result = execute_chain(
            REVISION_PROMPT,
            {
                "question": state["question"],
                "answer": state["answer"],
            },
            model,
        )

        return {
            **updates,
            **register_metrics(
                state, result, "revision"
            ),
            "answer": (
                result["text"].strip()
                or state["answer"]
            ),
            "revisions": revisions + 1,
        }

    except Exception as error:
        return {
            **updates,
            **register_failure(
                state, model, "revision", error
            ),
            "revisions": revisions + 1,
            "warnings": [
                *state.get("warnings", []),
                "Revisão indisponível. "
                "Resposta anterior preservada.",
            ],
        }


def finalize(state: RomaState):
    """Finaliza o processamento."""

    return register_step(state, "finalize")
