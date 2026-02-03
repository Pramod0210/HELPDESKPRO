import os
from dotenv import load_dotenv

load_dotenv()

IS_DOCKER = os.getenv("IS_DOCKER", "false").lower() == "true"

DATABASE_URL = (
    os.getenv("DATABASE_URL_DOCKER")
    if IS_DOCKER
    else os.getenv("DATABASE_URL_LOCAL")
)

REDIS_URL = (
    os.getenv("REDIS_URL_DOCKER")
    if IS_DOCKER
    else os.getenv("REDIS_URL_LOCAL")
)

QDRANT_HOST = (
    os.getenv("QDRANT_HOST_DOCKER")
    if IS_DOCKER
    else os.getenv("QDRANT_HOST_LOCAL")
)

QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
QDRANT_COLLECTION = "helpdesk_documents"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Safety checks
assert DATABASE_URL, "DATABASE_URL not set"
assert OPENAI_API_KEY, "OPENAI_API_KEY not set"


LLM_MODEL = "gpt-4o-mini"
EMBEDDING_MODEL = "text-embedding-3-large"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
