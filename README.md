# Ingestão e Busca Semântica com LangChain e Postgres

Lê `document.pdf`, grava os embeddings no PostgreSQL (pgVector) e responde perguntas via CLI usando **apenas** o conteúdo do PDF.

- `src/ingest.py`: PDF → chunks (1000 caracteres, overlap 150) → embeddings → pgVector. Reexecutar substitui a collection (não duplica).
- `src/search.py`: vetoriza a pergunta, busca os 10 chunks mais próximos (`k=10`), monta o prompt e chama a LLM.
- `src/chat.py`: chat no terminal.

## Requisitos

- Python 3.11+ (testado com 3.13), Docker + Docker Compose
- API key da OpenAI **ou** do Google (Gemini)

## Como executar

```bash
# 1. Ambiente virtual e dependências
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configuração: copie e preencha a API key do provedor escolhido
cp .env.example .env

# 3. Banco de dados (Postgres + pgVector)
docker compose up -d

# 4. Ingestão do PDF
python src/ingest.py

# 5. Chat
python src/chat.py
```

Exemplo:

```
PERGUNTA: Qual o faturamento da Empresa SuperTechIABrazil?
RESPOSTA: O faturamento foi de 10 milhões de reais.

PERGUNTA: Quantos clientes temos em 2024?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.
```

Digite `sair` (ou Ctrl+D) para encerrar.

## Configuração (`.env`)

| Variável | Descrição |
|---|---|
| `LLM_PROVIDER` | `openai` (padrão) ou `google` |
| `OPENAI_API_KEY`, `OPENAI_EMBEDDING_MODEL`, `OPENAI_LLM_MODEL` | provedor OpenAI |
| `GOOGLE_API_KEY`, `GOOGLE_EMBEDDING_MODEL`, `GOOGLE_LLM_MODEL` | provedor Google |
| `DATABASE_URL` | já aponta para o banco do `docker-compose.yml` |
| `PG_VECTOR_COLLECTION_NAME` | nome da collection |
| `PDF_PATH` | PDF a ingerir (padrão: `document.pdf`) |

Os modelos do `.env.example` são os mais leves de cada provedor, mas nomes e versões mudam: confira a documentação oficial e ajuste se algum estiver descontinuado.

**Trocar de modelo de embeddings:** os vetores de modelos diferentes têm dimensões diferentes. Ao trocar, apague o volume (`docker compose down -v`, depois `up -d`) e rode `python src/ingest.py` de novo.
