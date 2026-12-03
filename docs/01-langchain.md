# 1. Fundamentos do LangChain

[Voltar ao README](../README.md)

## Modelos de linguagem

Um LLM (Large Language Model) é um modelo treinado para processar e gerar linguagem. Tokens são unidades de processamento que podem corresponder a palavras, fragmentos ou outros símbolos. Uma aplicação envia uma entrada ao modelo e recebe uma saída; a API pode também devolver metadados de consumo. O modelo não é uma base de fatos verificados e pode produzir informações incorretas.

## O que é LangChain?

LangChain é um ecossistema de bibliotecas para desenvolver aplicações com modelos de linguagem. Ele não é um LLM: fornece interfaces e componentes que permitem integrar modelos, organizar instruções, processar respostas e combinar operações. Para uma única chamada, um SDK direto pode ser suficiente; a vantagem das abstrações aumenta quando a aplicação possui componentes reutilizáveis.

`langchain-core` fornece abstrações fundamentais. Pacotes de integração, como `langchain-google-genai`, conectam essas abstrações a serviços específicos. LangGraph é uma biblioteca complementar para fluxos com estado e controle explícito.

## Mensagens e templates

Modelos de chat recebem mensagens com papéis. A mensagem de sistema descreve instruções e a mensagem humana contém a solicitação. Um template separa as instruções fixas das variáveis preenchidas durante a execução.

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "Explique conceitos de programação em português."),
    ("human", "{question}"),
])
```

No ROMA, existem quatro templates: classificação, geração, avaliação e revisão. A separação permite alterar as instruções sem alterar as conexões do grafo. Instruções não garantem que o modelo sempre respeite o formato solicitado; por isso o código trata resultados inesperados.

## Chains e LCEL

Uma chain combina componentes executáveis. LCEL (LangChain Expression Language) permite expressar essa composição com `|`, operador sobrecarregado pelos componentes compatíveis. A saída de uma etapa alimenta a próxima.

```python
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
import os

load_dotenv()
model = ChatGoogleGenerativeAI(
    model=os.environ["GEMINI_FAST_MODEL"],
    google_api_key=os.environ["GOOGLE_API_KEY"],
)
chain = prompt | model | StrOutputParser()
print(chain.invoke({"question": "O que é uma fila?"}))
```

O exemplo pressupõe o template anterior e o `.env` configurado. `invoke` executa uma entrada; componentes compatíveis também oferecem interfaces como `batch`, `stream` e versões assíncronas. A disponibilidade efetiva depende da integração.

## Respostas e metadados

No ROMA, o parser é executado separadamente para preservar o objeto de mensagem original:

```python
chain = prompt | model
response = chain.invoke({"question": "O que é uma fila?"})
text = StrOutputParser().invoke(response)
usage = response.usage_metadata or {}
```

Assim é possível obter texto e metadados, como `input_tokens`, `output_tokens` e `total_tokens`. O parser transforma a mensagem em texto, mas não valida sua veracidade. Para formatos estruturados, existem abordagens como schemas e saídas estruturadas, dependendo do modelo.

## Aplicação no projeto

O arquivo `roma/models.py` centraliza a criação de modelos e a execução das chains. `roma/prompts.py` define as instruções. O mesmo mecanismo de execução é reutilizado em diferentes nós, evitando duplicação.

[Referência: documentação do LangChain](https://docs.langchain.com/)
