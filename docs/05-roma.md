# 5. Implementação do ROMA

[Voltar ao README](../README.md)

## Organização do código

| Arquivo | Responsabilidade |
|---|---|
| `config.py` | Carrega variáveis de ambiente, modelos e limite de revisão. |
| `models.py` | Instancia modelos, compõe chains e coleta metadados. |
| `prompts.py` | Define os quatro templates de instruções. |
| `state.py` | Declara a estrutura `RomaState`. |
| `nodes.py` | Implementa operações e atualizações do estado. |
| `graph.py` | Define roteamento, conexões, compilação e execução. |
| `app.py` | Recebe entradas e apresenta resultados com Streamlit e Graphviz. |

## Percursos possíveis

Na estratégia automática, o modelo leve classifica a solicitação. Nas estratégias rápida e detalhada, a escolha é definida pelo código sem chamada adicional de classificação. A geração utiliza o modelo selecionado. Se falhar, o fallback tenta o outro modelo. Após sucesso, a resposta é avaliada pelo modelo leve e pode ser revisada uma vez. Se a avaliação ou revisão falhar, a resposta já gerada é preservada quando disponível.

A função `run_roma` valida a entrada, inicializa o estado e executa o grafo. O estado final é devolvido à interface. Não há garantia de resposta quando ambos os modelos estão indisponíveis.

## Métricas

- `api_calls`: tentativas registradas pela aplicação, incluindo falhas.
- `input_tokens`, `output_tokens`, `total_tokens`: valores acumulados a partir dos metadados disponíveis.
- `elapsed_seconds`: tempo acumulado das chamadas bem-sucedidas registradas.
- Tempo total na interface: duração de toda a execução, incluindo etapas e falhas.
- `execution_path`: sequência de nós visitados.
- `call_history`: registros das operações realizadas.

`get_model` utiliza `lru_cache` para reutilizar instâncias dos clientes, não para armazenar respostas. A configuração da integração possui timeout de 30 segundos e `max_retries=0`; o fallback é controlado pelo workflow.

## Resultados observados durante o desenvolvimento

| Estratégia / pergunta | Tempo total | Tokens registrados | Tentativas | Resultado |
|---|---:|---:|---:|---|
| Rápida — O que é uma lista em Python? | 5,08 s | 1470 | 2 | Resposta gerada |
| Automática — Qual é a capital do Brasil? | 2,76 s | 287 | 3 | Percurso simples |
| Detalhada — Compare BFS e DFS | 46,73 s | 1776 | 3 | Fallback bem-sucedido |
| Rápida — execução com ambos os modelos indisponíveis | 58,64 s | 0 | 2 | Erro controlado |

Valores registrados nas capturas de tela do desenvolvimento. São exemplos de funcionamento, não um benchmark: as perguntas e condições diferem. Zero tokens registrados não significa necessariamente ausência de consumo no provedor.

## Testes automatizados

O `unittest` organiza os testes e `unittest.mock.patch` substitui a função de integração com a API. Os testes verificam o fluxo com respostas e erros simulados. Isso permite testar decisões de maneira reproduzível sem consumir a cota do provedor.

| Grupo | Testes |
|---|---|
| Estratégias | `test_automatic_complex`, `test_automatic_simple`, `test_detailed_strategy`, `test_fast_strategy` |
| Falhas | `test_both_models_fail`, `test_classification_failure`, `test_evaluation_failure`, `test_fallback`, `test_revision_failure` |
| Revisão | `test_revision`, `test_revision_limit` |
| Validação | `test_empty_question`, `test_invalid_strategy` |

Resultado informado após a renomeação do projeto: 13 testes aprovados. Esses testes não comprovam qualidade factual das respostas nem disponibilidade dos serviços externos.

## Melhorias futuras

- Integrar outros provedores e comparar custo, latência e qualidade com um conjunto fixo de perguntas.
- Diferenciar tentativas de fallback de recuperações bem-sucedidas nas mensagens da interface.
- Permitir testes simulados sem exigir credenciais reais na importação.
- Derivar a visualização diretamente da estrutura executável para evitar divergências.
- Adicionar persistência ou recuperação de documentos caso o objetivo do projeto seja ampliado.

## Conclusão

O estudo demonstra como LangChain pode organizar a integração com modelos e como LangGraph pode controlar um fluxo não linear. O ROMA evidencia a seleção condicional, o tratamento de falhas, a revisão limitada e a observação do percurso. A arquitetura facilita alterações futuras, mas não elimina as limitações dos modelos e serviços externos.
