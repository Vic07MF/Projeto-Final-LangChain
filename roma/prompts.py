
from langchain_core.prompts import ChatPromptTemplate


CLASSIFICATION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """Você é um classificador de tarefas.

Classifique a solicitação em uma das categorias:

SIMPLES:
- Perguntas objetivas.
- Definições.
- Resumos curtos.
- Operações básicas.

COMPLEXA:
- Programação elaborada.
- Análises aprofundadas.
- Problemas com múltiplas etapas.
- Comparações técnicas.

Responda exclusivamente SIMPLES ou COMPLEXA."""
    ),
    ("human", "{question}"),
])


GENERATION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """Você é um assistente especializado em fornecer
respostas claras, corretas e bem estruturadas.

Responda em português brasileiro.

Adapte a profundidade da resposta à solicitação.
Não invente informações.
Indique incertezas quando necessário."""
    ),
    ("human", "{question}"),
])


EVALUATION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """Você é um avaliador de respostas.

Analise os seguintes critérios:
- Relevância.
- Clareza.
- Coerência.
- Atendimento à solicitação.

Responda exclusivamente APROVADA ou REVISAR.

Sua avaliação não constitui uma verificação
independente da veracidade das informações."""
    ),
    (
        "human",
        """Pergunta:
{question}

Resposta:
{answer}"""
    ),
])


REVISION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """Revise a resposta apresentada.

Melhore sua clareza, coerência e relevância.
Corrija possíveis inconsistências.
Não invente informações.

Responda em português brasileiro."""
    ),
    (
        "human",
        """Pergunta original:
{question}

Resposta anterior:
{answer}"""
    ),
])
