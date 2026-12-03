# 2. OpenRouter e seleção de modelos

[Voltar ao README](../README.md)

## O problema de integrar vários modelos

Provedores podem ter APIs, credenciais, formatos de resposta, limites e preços diferentes. Uma camada de integração reduz o acoplamento, mas não elimina diferenças de capacidades, disponibilidade ou comportamento.

## OpenRouter

OpenRouter é um serviço que disponibiliza acesso a modelos de diferentes fornecedores por meio de uma API unificada, com interface compatível com a API de chat da OpenAI. Essa compatibilidade de protocolo não significa que todos os modelos sejam da OpenAI.

Uma aplicação pode indicar o modelo desejado em uma requisição. O serviço também oferece mecanismos de roteamento entre endpoints e opções de fallback, sujeitos à configuração e às capacidades disponíveis. O acesso pode envolver créditos, cobrança por consumo ou modelos com acesso gratuito e limites próprios. Preços e condições devem ser consultados no catálogo oficial.

## Exemplo conceitual de integração

Com um pacote de integração compatível, como `langchain-openai`, é possível configurar o endpoint do OpenRouter. O exemplo abaixo é ilustrativo e não foi executado no ROMA; exige instalar a dependência adicional e definir as variáveis de ambiente.

```python
import os
from langchain_openai import ChatOpenAI

model = ChatOpenAI(
    model=os.environ["OPENROUTER_MODEL"],
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)
print(model.invoke("Explique grafos em duas frases.").content)
```

## Critérios de seleção

| Critério | Como avaliar |
|---|---|
| Custo | Preços de entrada e saída, tokens e eventuais tarifas adicionais. |
| Latência | Tempo observado em várias chamadas comparáveis. |
| Qualidade | Avaliação com tarefas e critérios definidos previamente. |
| Disponibilidade | Erros, limites e taxa de sucesso. |
| Capacidade | Contexto, modalidades, ferramentas e formatos suportados. |

Uma estimativa básica de custo, quando o preço é informado por milhão de tokens, é `(tokens_entrada * preco_entrada + tokens_saida * preco_saida) / 1_000_000`. A cobrança real pode incluir outras categorias.

## Relação com o ROMA

A proposta inicial considerava OpenRouter. Problemas de acesso durante a criação da conta impediram a integração prática, então o projeto utiliza dois modelos Gemini através de `ChatGoogleGenerativeAI`.

A escolha automática do ROMA é baseada na complexidade estimada, não em uma tabela dinâmica de preços. O fallback troca o modelo em caso de falha. Como ambos pertencem ao mesmo ecossistema, uma indisponibilidade compartilhada pode afetar os dois. Uma integração futura com vários provedores exigiria adaptar a camada de modelos e validar compatibilidade, credenciais e metadados.

[Documentação OpenRouter](https://openrouter.ai/docs) · [Catálogo de modelos](https://openrouter.ai/models)
