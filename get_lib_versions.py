import importlib.metadata
packages = [
"fastapi",
"uvicorn",
"sqlalchemy",
"psycopg2-binary",
"pydantic",
"python-multipart",
"celery",
"redis",
"qdrant-client",
"openai",
"langchain",
"langchain-community",
"sentence-transformers",
"pypdf",
"python-docx",
"markdown",
"streamlit",
"requests",
"ragas",
"pytest",
"coverage",
"python-dotenv",
"pytest-cov",
"httpx",
"pymupdf"
]
for pkg in packages:
    try:
        version = importlib.metadata.version(pkg)
        print(f"{pkg}=={version}")
    except importlib.metadata.PackageNotFoundError:
        print(f"{pkg} (not installed)")

# # serve static & templates
# app.mount("/static", StaticFiles(directory="../static"), name="static")
# templates = Jinja2Templates(directory="../templates")