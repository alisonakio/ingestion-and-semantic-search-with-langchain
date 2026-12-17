import os
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_postgres import PGVector

load_dotenv()

PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""

K = 10


def _require(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Variável de ambiente {name} não definida (veja .env.example).")
    return value


def get_embeddings():
    """Embeddings do provedor escolhido em LLM_PROVIDER (openai|google)."""
    if os.getenv("LLM_PROVIDER", "openai") == "google":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        _require("GOOGLE_API_KEY")
        return GoogleGenerativeAIEmbeddings(model=_require("GOOGLE_EMBEDDING_MODEL"))

    from langchain_openai import OpenAIEmbeddings

    _require("OPENAI_API_KEY")
    return OpenAIEmbeddings(model=_require("OPENAI_EMBEDDING_MODEL"))


def get_llm():
    if os.getenv("LLM_PROVIDER", "openai") == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(model=_require("GOOGLE_LLM_MODEL"), temperature=0)

    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=_require("OPENAI_LLM_MODEL"), temperature=0)


def get_store():
    return PGVector(
        embeddings=get_embeddings(),
        collection_name=_require("PG_VECTOR_COLLECTION_NAME"),
        connection=_require("DATABASE_URL"),
        use_jsonb=True,
    )


def search_prompt(question=None):
    """Retorna a chain (pergunta -> resposta). Com `question`, já devolve a resposta."""
    store = get_store()
    llm = get_llm()
    prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)

    def retrieve(pergunta):
        results = store.similarity_search_with_score(pergunta, k=K)
        contexto = "\n\n".join(doc.page_content for doc, _score in results)
        return {"contexto": contexto, "pergunta": pergunta}

    chain = RunnableLambda(retrieve) | prompt | llm | StrOutputParser()
    return chain.invoke(question) if question else chain
