
from roma.models import (
    execute_chain,
    get_fast_model,
    get_advanced_model,
)

from roma.prompts import GENERATION_PROMPT


def main():
    question = "Explique a diferença entre uma árvore e um grafo."

    models = [
        get_fast_model(),
        get_advanced_model(),
    ]

    for model in models:
        print("\n" + "=" * 60)
        print(f"MODELO: {model}")
        print("=" * 60)

        try:
            result = execute_chain(
                GENERATION_PROMPT,
                {"question": question},
                model,
            )

            print("\nRESPOSTA:")
            print(result["text"])

            print("\nMÉTRICAS:")
            print(f"Entrada: {result['input_tokens']} tokens")
            print(f"Saída: {result['output_tokens']} tokens")
            print(f"Total: {result['total_tokens']} tokens")
            print(f"Tempo: {result['elapsed_seconds']} segundos")

        except Exception as error:
            print(f"ERRO: {error}")


if __name__ == "__main__":
    main()
