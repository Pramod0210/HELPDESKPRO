import time
import logging

logger = logging.getLogger(__name__)

def escalate_to_expert(query: str):
    # Network + human review latency
    time.sleep(1)
    logger.info(f"[ESCALATION] Sent to expert queue: {query}")
