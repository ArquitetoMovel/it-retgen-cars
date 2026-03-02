# IT-RET-GEN Cars

> **Preenchimento Iterativo de Templates · Recuperação via LLM · Geração Estruturada**

Um pipeline experimental que combina três técnicas de engenharia de prompts — **IT** (Iterative Template Filling), **RET** (LLM-based Retrieval) e **GEN** (Structured Generation) — para produzir narrativas históricas ricas e densas em fatos sobre carros, utilizando LangChain e modelos GPT da OpenAI.

---

## Sumário

- [Visão Geral](#visão-geral)
- [A Técnica IT-RET-GEN](#a-técnica-it-ret-gen)
  - [IT — Preenchimento Iterativo de Templates](#it--preenchimento-iterativo-de-templates)
  - [RET — Recuperação via LLM](#ret--recuperação-via-llm)
  - [GEN — Geração Estruturada](#gen--geração-estruturada)
  - [Diagrama Completo do Pipeline](#diagrama-completo-do-pipeline)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Como Funciona (Passo a Passo)](#como-funciona-passo-a-passo)
- [Exemplos de Saída](#exemplos-de-saída)
- [Stack Tecnológica](#stack-tecnológica)
- [Primeiros Passos](#primeiros-passos)
  - [Pré-requisitos](#pré-requisitos)
  - [Instalação](#instalação)
  - [Configuração](#configuração)
  - [Execução](#execução)
- [Personalização](#personalização)
- [Decisões de Design](#decisões-de-design)
- [Limitações e Trabalhos Futuros](#limitações-e-trabalhos-futuros)

---

## Visão Geral

**IT-RET-GEN Cars** é um pipeline de encadeamento de prompts construído sobre o LangChain que responde perguntas abertas sobre a história de carros de forma mais **precisa, estruturada e rica em informações** do que uma única chamada ao LLM produziria.

Em vez de perguntar tudo ao modelo de uma só vez e torcer por uma resposta coerente, o pipeline divide o problema em três fases explícitas:

1. Um **template de rascunho estruturado** é montado a partir da pergunta do usuário, carregando placeholders nomeados (`[ADDITIONAL_INFO]`) para cada pedaço de contexto que a resposta final precisará.
2. Cada placeholder é **preenchido por uma chamada LLM dedicada e focada** — essencialmente usando o modelo como um motor de recuperação leve para um único fato (fabricante, ano, especificações técnicas, curiosidades, etc.).
3. O prompt agora rico em contexto é enviado mais uma vez ao LLM para uma **geração narrativa final e coesa**.

O resultado é uma resposta fundamentada em fatos explicitamente recuperados, em vez de depender do modelo para lidar com tudo em uma única inferência.

---

## A Técnica IT-RET-GEN

### IT — Preenchimento Iterativo de Templates

**IT** significa *Iterative Template Filling* (Preenchimento Iterativo de Templates). A ideia central é desacoplar *o que você quer saber* (a estrutura do template) de *como o modelo recupera isso* (consultas individuais e direcionadas).

Um `PromptTemplate` é montado a partir da pergunta do usuário. Esse template já define a **forma** da resposta final — ele lista as categorias de informação que devem estar presentes — mas cada dado é inicialmente representado como um placeholder `[ADDITIONAL_INFO]`:

```text
- Fabricante do carro [ADDITIONAL_INFO]
- Modelo do carro [ADDITIONAL_INFO]
- Ano de lançamento do carro [ADDITIONAL_INFO]
- Características técnicas do carro [ADDITIONAL_INFO]
- Curiosidades sobre o carro [ADDITIONAL_INFO]
```

O pipeline então **itera** sobre esses placeholders um a um, preenchendo-os em sequência antes da etapa de geração final.

**Por que iterar em vez de preencher tudo de uma vez?**

Cada chamada de preenchimento é *focada*: o modelo responde uma única pergunta precisa. Isso produz respostas mais curtas, densas e precisas do que pedir vários fatos simultaneamente em um prompt verboso. Também é mais fácil de depurar — cada preenchimento pode ser inspecionado de forma independente.

---

### RET — Recuperação via LLM

**RET** significa *LLM-based Retrieval* (Recuperação via LLM). O RAG clássico usa um banco vetorial ou mecanismo de busca para recuperar documentos externos. Aqui, a "recuperação" é realizada *pelo próprio modelo de linguagem*: para cada placeholder `[ADDITIONAL_INFO]`, um prompt direcionado é construído e enviado ao LLM:

```text
Responda de forma objetiva e curta sobre o carro da pergunta '<pergunta do usuário>': <rótulo do item>
```

Isso explora o conhecimento paramétrico embutido nos pesos do modelo. Cada chamada de recuperação é:

- **Focada** — pergunta sobre exatamente um atributo.
- **Objetiva** — o prompt solicita explicitamente uma resposta curta e centrada em fatos.
- **Contextual** — a pergunta original do usuário é incluída para que o modelo saiba *sobre qual carro* está sendo perguntado.

Os trechos recuperados são injetados de volta no prompt de rascunho sequencialmente, substituindo cada marcador `[ADDITIONAL_INFO]` na ordem em que aparecem.

> **Nota de design:** Isso não é RAG tradicional (sem embeddings, sem banco vetorial). É mais próximo de *auto-consulta* ou *auto-enriquecimento iterativo* — o mesmo modelo que gerará a resposta final também é usado para reunir seu próprio contexto. Isso mantém a stack mínima enquanto ainda entrega expansão de contexto estruturada.

---

### GEN — Geração Estruturada

**GEN** significa *Structured Generation* (Geração Estruturada). Após todos os placeholders serem preenchidos, o prompt não é mais um template esparso — é uma *especificação rica em contexto* que já contém:

- A pergunta original do usuário.
- O papel de domínio do modelo (especialista em carros antigos).
- A lista completa de fatos, cada slot agora populado com uma resposta recuperada.

Esse prompt enriquecido é enviado em uma única chamada final ao LLM. Como todos os fatos necessários já estão presentes, o modelo pode se concentrar inteiramente na **qualidade da escrita** — fluidez narrativa, tom, coerência — sem precisar gerar e lembrar fatos ao mesmo tempo.

A saída é um documento Markdown bem estruturado salvo como arquivo `.md`.

---

### Diagrama Completo do Pipeline

```text
Pergunta do usuário
        │
        ▼
┌─────────────────────────────────────────────┐
│  IT — Construção do Template de Rascunho    │
│  PromptTemplate + slots [ADDITIONAL_INFO]   │
└─────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────┐
│  RET — Preenchimento Iterativo              │
│  Para cada slot [ADDITIONAL_INFO]:          │
│    1. Extrai rótulo do item do rascunho     │
│    2. Monta prompt de recuperação focado    │
│    3. Chama o LLM → obtém resposta factual  │
│    4. Substitui o placeholder no rascunho  │
└─────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────┐
│  GEN — Geração Final Estruturada            │
│  Prompt enriquecido → LLM → Markdown        │
└─────────────────────────────────────────────┘
        │
        ▼
   final_response.md
```

---

## Estrutura do Projeto

```text
it-retgen-cars/
├── it_ret_gen_cars.py       # Pipeline principal — lógica IT, RET e GEN
├── prompts_templates.py     # Definições de prompt e contagem de placeholders
├── requirements.txt         # Dependências Python (versões fixadas)
├── .env                     # Chaves de API (não versionado)
├── final_response.md        # Última saída gerada (padrão HB20)
├── final_response_hb20.md   # Saída de exemplo — Hyundai HB20
├── final_response_corsa.md  # Saída de exemplo — Chevrolet Corsa
├── final_response_uno.md    # Saída de exemplo — Fiat Uno
└── README.md                # Este arquivo
```

### Arquivos Principais

| Arquivo | Responsabilidade |
| --- | --- |
| `it_ret_gen_cars.py` | Orquestra o pipeline de três fases; ponto de entrada |
| `prompts_templates.py` | Contém a classe `Prompts` com o template de rascunho e o contador de placeholders |

---

## Como Funciona (Passo a Passo)

```python
# 1. IT — Carrega o template com placeholders [ADDITIONAL_INFO]
draft_template = PromptTemplate.from_template(
    prompts.draft_prompt_to_car_history("{user_question}")
)
draft_prompt = draft_template.format(user_question=user_question)

# 2. Conta quantos slots de placeholder existem (menos o slot de instrução)
additional_infos_count = prompts.count_draft_additional_infos(draft_prompt)

# 3. RET — Preenche cada slot com uma chamada LLM focada
for i in range(additional_infos_count):
    item_label = draft_itens[i+1].split('\n')[-1].strip()
    fill_prompt = f"Responda de forma objetiva e curta sobre o carro da pergunta '{user_question}': {item_label}"
    additional_info = chain.invoke(fill_prompt)
    draft_prompt = draft_prompt.replace("[ADDITIONAL_INFO]", additional_info, 1)

# 4. GEN — Geração final com o prompt enriquecido
response = chain.invoke(draft_prompt)
```

### Lógica de Contagem de Placeholders

O método `Prompts.count_draft_additional_infos` conta as ocorrências de `[ADDITIONAL_INFO]` no template formatado e subtrai **1** — porque a primeira ocorrência aparece dentro do próprio texto de instrução do template (a meta-instrução dizendo ao modelo o que fazer com os placeholders) e não deve ser preenchida:

```python
def count_draft_additional_infos(self, draft_prompt: str) -> int:
    return draft_prompt.count("[ADDITIONAL_INFO]") - 1  # desconta o placeholder de instrução
```

---

## Exemplos de Saída

O repositório inclui três saídas pré-geradas que ilustram a técnica aplicada a carros diferentes:

| Arquivo | Pergunta |
| --- | --- |
| [final_response_hb20.md](final_response_hb20.md) | *"Qual é a história do HB20?"* |
| [final_response_corsa.md](final_response_corsa.md) | *"Fale sobre o Corsa no Brasil."* |
| [final_response_uno.md](final_response_uno.md) | *"Qual é a história do Uno?"* |

Cada saída contém:

- Uma introdução narrativa gerada na fase GEN.
- A lista explícita de slots preenchidos (fabricante, modelo, ano, especificações, curiosidades).
- Detalhes contextuais ricos — Copa HB20, história da planta de Gravataí, injeção eletrônica do Uno, etc.

---

## Stack Tecnológica

| Componente | Biblioteca / Serviço |
| --- | --- |
| LLM | OpenAI `gpt-5-mini` (temperature = 0) |
| Orquestração | [LangChain](https://python.langchain.com/) `1.2.x` |
| Gerenciamento de prompts | `langchain_core.prompts.PromptTemplate` |
| Parsing de saída | `langchain_core.output_parsers.StrOutputParser` |
| Variáveis de ambiente | `python-dotenv` |
| Runtime | Python 3.11+ |

> **Por que temperature = 0?**
>
> A fase RET precisa de *consistência factual*, não de criatividade. Definir a temperatura como zero maximiza o determinismo nas chamadas de recuperação, reduzindo alucinações de datas, especificações e nomes.

---

## Primeiros Passos

### Pré-requisitos

- Python 3.11 ou superior
- Uma chave de API da OpenAI com acesso ao `gpt-5-mini`

### Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/ArquitetoMovel/it-retgen-cars.git
cd it-retgen-cars

# 2. Crie e ative um ambiente virtual
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# 3. Instale as dependências
pip install -r requirements.txt
```

### Configuração

Crie um arquivo `.env` na raiz do projeto:

```env
OPENAI_API_KEY=sk-...
```

O `load_dotenv()` em `it_ret_gen_cars.py` carrega isso automaticamente na inicialização.

### Execução

```bash
# Pergunta padrão (HB20)
python it_ret_gen_cars.py
```

Para perguntar sobre outro carro, edite a variável `user_question` em `it_ret_gen_cars.py`:

```python
user_question = "Fale sobre o Fusca no Brasil."
```

O pipeline produzirá um `final_response.md` na raiz do projeto.

---

## Personalização

### Adicionando novos slots de informação

Abra `prompts_templates.py` e adicione uma nova linha com `[ADDITIONAL_INFO]` à lista dentro de `draft_prompt_to_car_history`:

```text
- País de fabricação do carro [ADDITIONAL_INFO]
- Impacto ambiental e versões elétricas [ADDITIONAL_INFO]
```

O pipeline detecta e preenche todos os slots automaticamente — nenhuma alteração é necessária em `it_ret_gen_cars.py`.

### Mudando o domínio

A técnica não está limitada a carros. Substitua o papel do sistema e a lista de itens em `draft_prompt_to_car_history` para adaptar o IT-RET-GEN a qualquer domínio de conhecimento estruturado — motocicletas, aeronaves, eventos históricos, álbuns musicais, etc.

### Trocando o modelo

Altere o ID do modelo em `it_ret_gen_cars.py`:

```python
llm = init_chat_model("gpt-4o", temperature=0)
```

Qualquer modelo suportado por `langchain.chat_models.init_chat_model` funciona sem outras alterações.

---

## Decisões de Design

| Decisão | Justificativa |
| --- | --- |
| **Único LLM para RET e GEN** | Minimiza overhead de tokens na troca de contexto; o mesmo modelo é coerente em ambas as fases |
| **`replace(..., 1)` para preenchimento sequencial** | Cada placeholder é substituído exatamente uma vez, em ordem, preservando a estrutura do template |
| **`temperature=0`** | Melhora a precisão factual na fase RET; saída determinística facilita a depuração |
| **StrOutputParser** | Mantém o pipeline enxuto — nenhum esquema de saída estruturada é necessário para este caso de uso |
| **Saída em Markdown** | Legível por humanos e diretamente publicável em wikis, documentações ou blogs de entusiastas de carros |

---

## Limitações e Trabalhos Futuros

| Limitação | Melhoria potencial |
| --- | --- |
| O conhecimento paramétrico do LLM pode estar desatualizado ou incorreto | Integrar uma etapa de recuperação real (busca na web, API da Wikipedia) na fase RET |
| Todos os preenchimentos usam um prompt genérico com a pergunta do usuário | Tornar os prompts de preenchimento mais específicos por tipo de slot (ano → prompt especializado em datas) |
| Nenhuma validação dos fatos recuperados | Adicionar uma cadeia de verificação que valide os slots preenchidos antes do GEN |
| Formato de saída único (narrativa Markdown) | Suportar JSON, HTML ou esquemas estruturados como alvos de saída |
| Chamadas de API sequenciais aumentam a latência | Paralelizar chamadas RET independentes usando `asyncio` / `ainvoke` |
| `user_question` está hardcoded no código | Expor um argumento de linha de comando ou endpoint REST |

---

## Licença

Este projeto é de código aberto. Contribuições e adaptações são bem-vindas.

---

> Desenvolvido com LangChain · Powered by OpenAI · Técnica: IT-RET-GEN
