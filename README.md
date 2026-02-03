
curl -X POST "http://127.0.0.1:8000/documents/upload" \
  -F "file=@/Users/pramod.kumar/Downloads/Projects/Assignments/HelpDeskPro/MemP.pdf"


curl -X POST http://127.0.0.1:8000/feedback/submit \
  -H "Content-Type: application/json" \
  -d '{
        "message_id": "abc123",
        "thread_id": "thread123",
        "rating": "NOT_HELPFUL",
        "comment": "Answer was incomplete",
        "sources": ["MemP.pdf"],
        "query": "What is this document about?"
      }'
