
from time import perf_counter

from roma.graph import run_roma, graph


def main():
    print("=" * 60)
    print("ROMA - LANGGRAPH")
    print("=" * 60)

    question = input("\nDigite sua pergunta: ")

    print("\nEstratégias disponíveis:")
    print("1 - Automática")
    print("2 - Rápida")
    print("3 - Detalhada")

    option = input("\nSelecione: ")

    strategies = {
        "1": "automatic",
        "2": "fast",
        "3": "detailed",
    }

    strategy = strategies.get(option, "automatic")

    print("\nExecutando o grafo...\n")

    start = perf_counter()

    result = run_roma(question, strategy)

    duration = perf_counter() - start

    print("=" * 60)
    print("RESPOSTA FINAL")
    print("=" * 60)

    if result.get("error"):
        print("Não foi possível gerar uma resposta.")
        print(result["error"])
    else:
        print(result.get("answer", ""))

    print("\n" + "=" * 60)
    print("MÉTRICAS")
    print("=" * 60)

    print("Estratégia:", result.get("strategy"))
    print("Complexidade:", result.get("complexity"))
    print("Modelo selecionado:", result.get("selected_model"))
    print("Modelo utilizado:", result.get("used_model"))
    print("Avaliação:", result.get("evaluation"))
    print("Revisões:", result.get("revisions"))
    print("Fallback:", result.get("fallback_used"))
    print("Chamadas:", result.get("api_calls"))
    print("Tokens de entrada:", result.get("input_tokens"))
    print("Tokens de saída:", result.get("output_tokens"))
    print("Total de tokens:", result.get("total_tokens"))
    print(f"Tempo total: {duration:.3f} segundos")

    print("\nCAMINHO PERCORRIDO:")

    print(" -> ".join(result.get("execution_path", [])))

    print("\nHISTÓRICO DE CHAMADAS:")

    for call in result.get("call_history", []):
        print(call)

    print("\nAVISOS:")

    for warning in result.get("warnings", []):
        print("-", warning)

    print("\nGRAFO MERMAID:")
    print(graph.get_graph().draw_mermaid())


if __name__ == "__main__":
    main()
