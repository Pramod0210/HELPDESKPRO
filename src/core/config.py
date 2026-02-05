import os
from dotenv import load_dotenv

load_dotenv()

IS_DOCKER = os.getenv("IS_DOCKER", "false").lower() == "true"

def must_get(var: str) -> str:
    value = os.getenv(var)
    assert value, f"Environment variable `{var}` is not set"
    return value


DATABASE_URL = (
    must_get("DATABASE_URL_DOCKER")
    if IS_DOCKER
    else must_get("DATABASE_URL_LOCAL")
)

REDIS_URL = (
    must_get("REDIS_URL_DOCKER")
    if IS_DOCKER
    else must_get("REDIS_URL_LOCAL")
)

QDRANT_HOST = (
    must_get("QDRANT_HOST_DOCKER")
    if IS_DOCKER
    else must_get("QDRANT_HOST_LOCAL")
)

QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
QDRANT_COLLECTION = "helpdesk_documents"

OPENAI_API_KEY = must_get("OPENAI_API_KEY")

LLM_MODEL = "gpt-4o-mini"
EMBEDDING_MODEL = "text-embedding-3-large"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
