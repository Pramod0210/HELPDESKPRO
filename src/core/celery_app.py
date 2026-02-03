from celery import Celery
from src.core.config import REDIS_URL

celery_app = Celery(
    "helpdeskpro",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

# celery_app.autodiscover_tasks(["src.workers"])
import src.workers.embedding_worker  
import src.workers.escalation_worker  
