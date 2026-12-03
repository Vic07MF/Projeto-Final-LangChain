
from time import perf_counter

import graphviz
import streamlit as st

from roma.graph import run_roma
from roma.config import FAST_MODEL, ADVANCED_MODEL


st.set_page_config(
    page_title="ROMA",
    
    layout="wide",
)

st.markdown("""
<style>
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

h1 {
    color: #F5CB5C;
    letter-spacing: 3px;
}

[data-testid="stMetric"] {
    background: #333533;
    border: 1px solid #555753;
    padding: 16px;
    border-radius: 8px;
}

[data-testid="stMetricValue"] {
    color: #F5CB5C;
}

.stButton > button {
    width: 100%;
    border-radius: 6px;
}

.stButton > button[kind="primary"] {
    background-color: #F5CB5C;
    color: #242423;
    font-weight: 600;
}

.stButton > button[kind="primary"] p {
    color: #242423;
}
</style>
""", unsafe_allow_html=True)


STRATEGIES = {
    "Automática": "automatic",
    "Rápida": "fast",
    "Detalhada": "detailed",
}

STRATEGY_DESCRIPTIONS = {
    "Automática": (
        "A IA classifica a complexidade da solicitação "
        "e seleciona o modelo."
    ),
    "Rápida": (
        "Seleciona diretamente o modelo leve, "
        "sem uma chamada adicional de classificação."
    ),
    "Detalhada": (
        "Prioriza o modelo avançado, utilizando "
        "uma alternativa em caso de falha."
    ),
}


def render_graph(result=None):
    """Representa o fluxo e destaca os nós executados."""

    result = result or {}

    path = result.get("execution_path", [])

    failed_nodes = set()

    if result.get("fallback_used"):
        if "generate_advanced" in path:
            failed_nodes.add("generate_advanced")
        elif "generate_fast" in path:
            failed_nodes.add("generate_fast")

    if result.get("error"):
        for node in reversed(path):
            if node in (
                "fallback",
                "generate_fast",
                "generate_advanced",
            ):
                failed_nodes.add(node)
                break

    dot = graphviz.Digraph()

    dot.attr(
        rankdir="LR",
        bgcolor="transparent",
        nodesep="0.4",
        ranksep="0.55",
    )

    dot.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fontname="Arial",
        fontsize="11",
        margin="0.2,0.12",
    )

    nodes = {
        "start": "START",
        "classify_task": "Classificar tarefa",
        "generate_fast": "Modelo leve",
        "generate_advanced": "Modelo avançado",
        "fallback": "Fallback",
        "evaluate_answer": "Avaliar resposta",
        "revise_answer": "Reformular resposta",
        "finalize": "Finalizar",
        "end": "END",
    }

    executed = set(path)

    if path:
        executed.update(["start", "end"])

    for node_id, label in nodes.items():

        if node_id in failed_nodes:
            fill = "#452828"
            border = "#E57373"

        elif node_id == "fallback" and node_id in executed:
            fill = "#594522"
            border = "#E6A23C"

        elif node_id in executed:
            fill = "#F5CB5C"
            border = "#F5CB5C"

        else:
            fill = "#333533"
            border = "#9C9E96"

        dot.node(
            node_id,
            label,
            fillcolor=fill,
            color=border,
            fontcolor=(
                "#242423"
                if fill == "#F5CB5C"
                else "#E8EDDF"
            ),
            penwidth="1.5",
        )

    edges = [
        ("start", "classify_task", ""),
        ("classify_task", "generate_fast", "Simples"),
        ("classify_task", "generate_advanced", "Complexa"),
        ("generate_fast", "evaluate_answer", "Sucesso"),
        ("generate_advanced", "evaluate_answer", "Sucesso"),
        ("generate_fast", "fallback", "Falha"),
        ("generate_advanced", "fallback", "Falha"),
        ("fallback", "evaluate_answer", "Sucesso"),
        ("fallback", "finalize", "Falha"),
        ("evaluate_answer", "revise_answer", "Revisar"),
        ("revise_answer", "evaluate_answer", ""),
        ("evaluate_answer", "finalize", "Encerrar"),
        ("finalize", "end", ""),
    ]

    full_path = ["start", *path, "end"] if path else []

    traversed = set(zip(full_path, full_path[1:]))

    for source, target, label in edges:

        active = (source, target) in traversed

        dot.edge(
            source,
            target,
            label=label,
            color="#F5CB5C" if active else "#9C9E96",
            fontcolor="#CFDBD5",
            penwidth="2.5" if active else "1",
            style="solid" if active else "dashed",
            fontsize="9",
        )

    st.graphviz_chart(dot)


# Estado da interface

if "result" not in st.session_state:
    st.session_state.result = None

if "duration" not in st.session_state:
    st.session_state.duration = 0.0


# Barra lateral

with st.sidebar:

    st.title("ROMA")

    st.caption("Todos os caminhos levam ao conhecimento.")

    st.divider()

    st.subheader("Configuração")

    strategy_label = st.radio(
        "Estratégia de execução",
        list(STRATEGIES.keys()),
    )

    st.info(STRATEGY_DESCRIPTIONS[strategy_label])

    st.divider()

    st.subheader("Modelos configurados")

    st.caption("Modelo leve")
    st.code(FAST_MODEL)

    st.caption("Modelo avançado")
    st.code(ADVANCED_MODEL)

    st.divider()

    st.subheader("Tecnologias")

    st.markdown("""
    - Python
    - LangChain
    - LangGraph
    - Gemini API
    - Streamlit
    """)

    st.caption(
        "Projeto feito para disciplina de LP2"
    )

    if st.button("Novo percurso"):
        st.session_state.result = None
        st.session_state.duration = 0.0
        st.rerun()


# Cabeçalho

st.title("ROMA")

st.markdown(
    "Orquestração inteligente de modelos de linguagem "
    "com LangChain e LangGraph."
)

st.caption(
    "Seleção de modelos, avaliação automática, "
    "fallback e observabilidade da execução."
)

st.divider()


# Entrada

question = st.text_area(
    "O que você deseja descobrir?",
    placeholder="Digite uma pergunta ou tarefa...",
    height=130,
)

if st.button(
    "Iniciar percurso",
    type="primary",
    width="stretch",
):

    if not question.strip():

        st.warning("Digite uma solicitação.")

    else:

        st.session_state.result = None

        try:

            with st.spinner(
                "Executando o grafo e processando a solicitação..."
            ):

                start = perf_counter()

                result = run_roma(
                    question,
                    STRATEGIES[strategy_label],
                )

                st.session_state.duration = (
                    perf_counter() - start
                )

                st.session_state.result = result

        except Exception as error:

            st.error(f"Erro na execução: {error}")


result = st.session_state.result


# Resultados

if result is not None:

    st.divider()

    st.subheader("Métricas da execução")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Tempo total",
        f"{st.session_state.duration:.2f} s",
    )

    c2.metric(
        "Total de tokens",
        result.get("total_tokens", 0),
    )

    c3.metric(
        "Tentativas de chamada",
        result.get("api_calls", 0),
    )

    c4.metric(
        "Revisões",
        result.get("revisions", 0),
    )

    st.caption(
        "Os tokens contabilizam apenas chamadas "
        "com metadados retornados pela API."
    )

    if result.get("fallback_used"):
        st.warning(
            "Fallback acionado durante a geração."
        )

    for warning in result.get("warnings", []):
        st.warning(warning)

    response_tab, graph_tab, history_tab, state_tab = st.tabs([
        "Resposta",
        "Grafo de execução",
        "Histórico de chamadas",
        "Estado compartilhado",
    ])

    with response_tab:

        st.subheader("Resposta final")

        if result.get("error"):

            st.error(
                "Não foi possível concluir a geração."
            )

            st.code(result["error"])

        else:

            st.markdown(result.get("answer", ""))

            st.divider()

            evaluation = result.get("evaluation", "")

            if evaluation == "APROVADA":
                st.success("Avaliação automática: APROVADA")

            else:
                st.info(f"Avaliação automática: {evaluation}")

            st.caption(
                "A avaliação por IA não garante "
                "a veracidade das informações."
            )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Modelo selecionado**")
            st.code(result.get("selected_model", "—"))

        with col2:

            st.markdown("**Modelo utilizado**")
            st.code(result.get("used_model", "—"))

    with graph_tab:

        st.subheader("Caminho percorrido")

        render_graph(result)

        st.caption(
            "Dourado: executado | Vermelho: falha | "
            "Âmbar: fallback | Cinza: não executado"
        )

        st.markdown("**Caminho percorrido**")

        st.code(
            " → ".join(result.get("execution_path", [])),
            language=None,
        )

    with history_tab:

        st.subheader("Histórico de chamadas à API")

        history = result.get("call_history", [])

        if history:
            st.dataframe(
                history,
                width="stretch",
                hide_index=True,
            )

        else:
            st.info("Nenhuma chamada registrada.")

        c1, c2 = st.columns(2)

        c1.metric(
            "Tokens de entrada",
            result.get("input_tokens", 0),
        )

        c2.metric(
            "Tokens de saída",
            result.get("output_tokens", 0),
        )

    with state_tab:

        st.subheader("Estado final do LangGraph")

        st.json(result)

else:

    st.divider()

    st.subheader("Caminhos possíveis")

    st.caption(
        "Execute uma solicitação para visualizar "
        "o caminho percorrido pelo grafo."
    )

    render_graph()


st.divider()

st.caption(
    "ROMA · Projeto acadêmico de LP2 · "
    "Desenvolvido com LangChain e LangGraph."
)
