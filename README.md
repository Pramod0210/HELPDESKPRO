
curl -X POST "http://127.0.0.1:8000/documents/upload" \
  -F "file=@/Users/pramod.kumar/Downloads/Projects/Assignments/HelpDeskPro/MemP.pdf"


curl -X POST http://127.0.0.1:8000/chat/query \        
  -H "Content-Type: application/json" \                                             
  -d '{
        "question": "What is this document about?",
        "thread_id": "thread-1"
      }'


curl -X POST http://127.0.0.1:8000/feedback/submit \
  -H "Content-Type: application/json" \
  -d '{
        "message_id": "abc123",
        "thread_id": "thread-1",
        "rating": "NOT_HELPFUL",
        "comment": "Answer was incomplete",
        "sources": ["MemP.pdf"],
        "query": "What is this document about?"
      }'
