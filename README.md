# ROMA

> Todos os caminhos levam ao conhecimento.

Projeto acadêmico de Linguagem de Programação II — Fatec Rio Claro, curso de Inteligência Artificial. O objetivo é estudar a biblioteca LangChain e aplicar seus conceitos em um fluxo de execução construído com LangGraph.

O nome ROMA vem da expressão “todos os caminhos levam a Roma”. A identidade visual, em grafite e dourado, é inspirada no elemento Conhecimento de Ordem Paranormal. No sistema, diferentes caminhos podem conduzir a uma resposta, embora falhas externas possam impedir sua geração.

## Documentação do estudo

- [Fundamentos e integração com modelos](docs/01-langchain.md)
- [OpenRouter e seleção de modelos](docs/02-openrouter.md)
- [Grafos e LangGraph](docs/03-langgraph.md)
- [Memória, RAG, ferramentas e agentes](docs/04-recursos.md)
- [Implementação, métricas e testes do ROMA](docs/05-roma.md)

## O que o sistema faz?

O ROMA recebe uma pergunta, seleciona um modelo Gemini, gera uma resposta e realiza uma avaliação automática. Se a geração falhar, tenta o outro modelo. Se a avaliação solicitar melhorias, pode reformular a resposta uma vez.

| Estratégia | Comportamento |
|---|---|
| Automática | Classifica a pergunta usando o modelo leve e escolhe o caminho correspondente. |
| Rápida | Seleciona diretamente o modelo leve. |
| Detalhada | Seleciona diretamente o modelo avançado. |

A interface apresenta a resposta, o percurso do grafo, o histórico de chamadas, o estado compartilhado e as métricas de execução.

## Arquitetura

```mermaid
flowchart TD
    S([Início]) --> C[Classificar tarefa]
    C -->|Simples| L[Modelo leve]
    C -->|Complexa| A[Modelo avançado]
    L -->|Sucesso| E[Avaliar resposta]
    A -->|Sucesso| E
    L -->|Falha| F[Fallback]
    A -->|Falha| F
    F -->|Sucesso| E
    F -->|Falha| Z[Finalizar]
    E -->|Revisar e dentro do limite| R[Reformular]
    R --> E
    E -->|Encerrar| Z
    Z --> T([Fim])
```

Diagrama simplificado dos percursos usuais. O LangGraph executa o fluxo; o Graphviz desenha sua representação na interface.

## Tecnologias

- Python 3.14.3 (ambiente utilizado no desenvolvimento).
- LangChain e LangChain Core: prompts, composição de componentes e processamento de respostas.
- LangChain Google GenAI: integração com Gemini.
- LangGraph: estado, nós e arestas condicionais.
- Streamlit: interface web em Python.
- Graphviz: visualização do percurso.
- python-dotenv: leitura de configurações locais.
- unittest e unittest.mock: testes automatizados.

A escolha do Streamlit também foi uma oportunidade de experimentar uma biblioteca diferente das interfaces desktop utilizadas em outros projetos, como CustomTkinter e PySide.

## Estrutura

```text
.
├── app.py
├── roma/
│   ├── __init__.py
│   ├── config.py
│   ├── models.py
│   ├── prompts.py
│   ├── state.py
│   ├── nodes.py
│   └── graph.py
├── examples/
│   ├── 01_primeira_chamada.py
│   ├── 02_testar_modelos.py
│   └── 03_testar_grafo.py
├── tests/test_graph.py
├── docs/
├── assets/
├── .env.example
├── .gitignore
└── requirements.txt
```

## Instalação (Windows / PowerShell)

```powershell
git clone https://github.com/Vic07MF/Projeto-Final-LangChain.git
cd Projeto-Final-LangChain
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Crie uma chave no [Google AI Studio](https://aistudio.google.com/) e preencha o `.env` local:

```dotenv
GOOGLE_API_KEY=sua_chave
GEMINI_FAST_MODEL=gemini-3.1-flash-lite
GEMINI_ADVANCED_MODEL=gemini-3.6-flash
```

## Execução

```powershell
python -m streamlit run app.py
```

Abra o endereço local informado no terminal. Escolha uma estratégia, digite uma pergunta e inicie o percurso.

### Exemplos pelo terminal

```powershell
python examples/01_primeira_chamada.py
python -m examples.02_testar_modelos
python -m examples.03_testar_grafo
```

Os exemplos demonstram a primeira chamada, a comparação de modelos e a execução do grafo sem interface.

### Testes

```powershell
python -m unittest discover -s tests -v
```

Na execução registrada durante o desenvolvimento, os 13 testes passaram. Eles simulam a função de chamada aos modelos, cobrindo estratégias, fallback, revisão, falhas e entradas inválidas. A configuração atual exige que `GOOGLE_API_KEY` esteja definida mesmo para importar o núcleo nos testes; as chamadas simuladas não consultam a API.

## Limitações e decisões

O OpenRouter foi estudado como alternativa de integração com vários provedores, mas problemas de acesso durante a criação da conta levaram à adoção do Gemini na implementação. O ROMA não realiza roteamento entre provedores nem cálculo monetário de custo. A seleção é baseada na estratégia e na complexidade estimada.

Durante testes reais houve respostas HTTP 503. O fallback recuperou algumas execuções; quando ambos os modelos falharam, o sistema encerrou com erro. A avaliação automática não garante veracidade factual. Não há memória conversacional, RAG ou pesquisa na internet implementados. Os tokens contabilizados dependem dos metadados retornados pela API.

## Referências

- [LangChain](https://docs.langchain.com/)
- [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
- [Gemini API](https://ai.google.dev/gemini-api/docs)
- [OpenRouter](https://openrouter.ai/docs)
- [Streamlit](https://docs.streamlit.io/)
- [Graphviz](https://graphviz.org/documentation/)
