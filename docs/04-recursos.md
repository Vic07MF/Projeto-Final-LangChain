# 4. Outros recursos do ecossistema

[Voltar ao README](../README.md)

Os conceitos desta seção complementam o estudo teórico. Eles não foram implementados no ROMA.

## Memória e contexto

Uma chamada isolada não mantém automaticamente todo o histórico de uma conversa. A aplicação pode armazenar mensagens e reenviá-las, resumir o histórico ou utilizar mecanismos de persistência. Em LangGraph, checkpointers podem persistir o estado de uma thread de execução. Isso é diferente de manter apenas o último resultado no `session_state` do Streamlit.

## Embeddings e RAG

Embeddings são representações numéricas de dados, frequentemente utilizadas para comparar similaridade semântica. Um banco vetorial pode armazenar esses vetores e recuperar itens próximos de uma consulta.

RAG (Retrieval-Augmented Generation) combina recuperação de informações e geração. Um fluxo típico é:

```mermaid
flowchart LR
    A[Documentos] --> B[Divisão em trechos]
    B --> C[Embeddings e índice]
    Q[Pergunta] --> R[Recuperação]
    C --> R
    R --> P[Prompt com contexto]
    Q --> P
    P --> M[Modelo]
    M --> S[Resposta]
```

A recuperação pode utilizar busca vetorial, textual ou híbrida. O contexto recuperado pode melhorar a fundamentação, mas não elimina alucinações nem garante que as fontes sejam confiáveis. É necessário avaliar a recuperação e a geração separadamente.

## Ferramentas

Uma ferramenta é uma função disponibilizada ao modelo ou ao workflow para executar uma operação externa, como consultar dados ou realizar cálculos. O modelo pode solicitar uma chamada, mas a aplicação precisa executar a função e devolver o resultado.

```python
from langchain_core.tools import tool

@tool
def somar(a: int, b: int) -> int:
    """Soma dois números inteiros."""
    return a + b

print(somar.invoke({"a": 2, "b": 3}))
```

O exemplo executa a ferramenta diretamente, sem agente ou chamada a um LLM. Para disponibilizá-la a um modelo, é necessário utilizar uma integração que suporte chamadas de ferramentas.

## Agentes e workflows

Um workflow define explicitamente etapas e transições. Um agente pode escolher dinamicamente quais ferramentas ou ações executar para atingir um objetivo. Existem combinações das duas abordagens. O ROMA é melhor descrito como workflow condicional: suas operações e caminhos são previamente definidos, ainda que o modelo participe da classificação e avaliação.

## Segurança e observabilidade

Entradas e conteúdos externos podem conter instruções maliciosas (prompt injection). Templates não são uma barreira de segurança suficiente. Aplicações com ferramentas devem limitar permissões, validar parâmetros, proteger segredos e exigir confirmação para ações sensíveis. Também é importante controlar tentativas, latência, consumo e registrar erros sem expor dados privados.

LangSmith é uma plataforma do ecossistema para rastreamento e avaliação de aplicações. O ROMA utiliza registros próprios, sem integração com LangSmith.

[LangChain](https://docs.langchain.com/) · [LangSmith](https://docs.langchain.com/langsmith/home)
