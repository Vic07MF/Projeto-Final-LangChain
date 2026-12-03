# 3. Grafos e LangGraph

[Voltar ao README](../README.md)

## Por que grafos?

Um grafo possui vértices e arestas. Em um workflow direcionado, os vértices representam operações e as arestas representam transições. Uma sequência linear é suficiente quando todas as etapas são fixas. Um grafo é útil quando existem decisões, caminhos alternativos e ciclos.

LangGraph permite construir workflows com estado compartilhado. Os nós recebem o estado e retornam atualizações. Arestas comuns definem transições fixas; arestas condicionais escolhem o próximo nó com base no estado.

## Exemplo mínimo sem API

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    number: int
    result: str

def classify(state: State):
    return {"result": "par" if state["number"] % 2 == 0 else "impar"}

workflow = StateGraph(State)
workflow.add_node("classify", classify)
workflow.add_edge(START, "classify")
workflow.add_edge("classify", END)
graph = workflow.compile()
print(graph.invoke({"number": 4, "result": ""}))
```

`TypedDict` descreve a estrutura esperada de um dicionário para ferramentas de tipagem; não constitui validação automática completa em tempo de execução. `compile()` prepara o grafo executável e `invoke()` inicia o processamento.

## Arestas condicionais no ROMA

Trecho de `roma/graph.py`:

```python
workflow.add_conditional_edges(
    "classify_task",
    route_model,
    {"fast": "generate_fast", "advanced": "generate_advanced"},
)
```

A função `route_model` consulta a complexidade armazenada no estado. Ela retorna uma chave do mapeamento, e o LangGraph determina qual nó executar. A decisão não está escondida dentro da função de geração.

## Estado, ciclos e encerramento

`RomaState` contém pergunta, estratégia, complexidade, modelos, resposta, avaliação, erros, métricas e histórico. Cada nó retorna apenas as atualizações necessárias. O estado é compartilhado durante uma execução; não é memória persistente de conversas.

O ROMA possui sete nós de operação: classificação, duas gerações, fallback, avaliação, revisão e finalização. A revisão retorna à avaliação, criando um ciclo direcionado. O limite de uma revisão e o `recursion_limit=15` são mecanismos de proteção. O limite de recursão controla superetapas do grafo, não diretamente chamadas à API.

## Visualização e execução

LangGraph é responsável pelo processamento. O método `graph.get_graph().draw_mermaid()` gera uma representação da estrutura. Na interface do ROMA, o desenho Graphviz é definido manualmente e destacado com base em `execution_path`. Alterações na estrutura executável devem ser refletidas no desenho manual.

LangGraph também oferece recursos como persistência por checkpoints, streaming e interrupções para intervenção humana. Esses recursos são possibilidades de expansão, não funcionalidades implementadas neste projeto.

[Documentação LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
