# RAG Document API

A FastAPI-based backend application that enables document upload and question-answering using Retrieval-Augmented Generation (RAG) with OpenAI and ChromaDB.

## Features

- 📄 **Multi-format Document Support**: Upload and process PDF, DOCX, and TXT files
- 🤖 **AI-Powered Q&A**: Ask questions about uploaded documents using OpenAI's LLM
- 🔍 **Vector Search**: Uses ChromaDB for efficient semantic search
- 🚀 **FastAPI**: Modern, fast web framework with automatic API documentation
- 🔄 **Auto-reload**: Development server with hot-reload support

## Prerequisites

- Python 3.9 or higher (tested with Python 3.14)
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- pip (Python package manager)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd rag-document-api
```

### 2. Create a Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- FastAPI - Web framework
- Uvicorn - ASGI server
- OpenAI - OpenAI API client
- ChromaDB - Vector database
- pypdf - PDF processing
- python-docx - DOCX processing
- And other required dependencies

### 4. Environment Configuration

Create a `.env` file in the project root directory:

```bash
# Copy the example file
cp .env.example .env
```

Or create `.env` manually with the following content:

```env
OPENAI_API_KEY=your_openai_api_key_here
CHROMA_DB_PATH=./chroma_db
EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-4o-mini
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K=3
CORS_ORIGINS_STR=http://localhost:3000,http://localhost:5173
```

**Important:** Replace `your_openai_api_key_here` with your actual OpenAI API key (without quotes).

### 5. Verify Installation

Test that everything is set up correctly:

```bash
python -c "from backend.app.main import app; print('✓ Installation successful!')"
```

## Running the Server

### Development Mode (with auto-reload)

From the project root directory:

```bash
python -m uvicorn backend.app.main:app --reload
```

The server will start on `http://127.0.0.1:8000`

### Production Mode

```bash
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, you can access:

- **Interactive API Docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Health Check

```http
GET /health
```

Returns server health status.

**Response:**
```json
{
  "status": "healthy",
  "message": "Service is operational"
}
```

### Upload Document

```http
POST /upload
Content-Type: multipart/form-data
```

Upload and process a document (PDF, DOCX, or TXT).

**Request:**
- `file`: The document file to upload

**Response:**
```json
{
  "message": "Document uploaded and processed successfully",
  "document_id": "uuid-here",
  "filename": "document.pdf",
  "chunks_created": 15
}
```

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/document.pdf"
```

### Ask Question

```http
POST /ask
Content-Type: application/json
```

Ask a question about uploaded documents.

**Request Body:**
```json
{
  "question": "What is the main topic of the document?",
  "top_k": 3
}
```

**Response:**
```json
{
  "answer": "The main topic is...",
  "sources": ["document.pdf"],
  "question": "What is the main topic of the document?"
}
```

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What is the main topic?\"}"
```

### List Documents

```http
GET /documents
```

Get a list of all uploaded documents.

**Response:**
```json
{
  "documents": [
    {
      "document_id": "uuid-here",
      "filename": "document.pdf",
      "upload_date": "2024-01-15T10:30:00",
      "chunk_count": 15
    }
  ],
  "total": 1
}
```

### Delete Document

```http
DELETE /documents/{document_id}
```

Delete a document and all its chunks.

**Response:**
```json
{
  "message": "Document {document_id} deleted successfully"
}
```

## Project Structure

```
rag-document-api/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app and routes
│   │   ├── config.py        # Configuration and settings
│   │   ├── rag.py           # RAG core logic
│   │   ├── models.py        # Pydantic models
│   │   └── utils.py         # Document processing utilities
│   └── __init__.py
├── chroma_db/               # Chroma database (created at runtime)
├── .env                     # Environment variables (create this)
├── .env.example             # Environment variables template
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Configuration Options

All configuration options can be set in the `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | **Required** |
| `CHROMA_DB_PATH` | Path to store Chroma database | `./chroma_db` |
| `EMBEDDING_MODEL` | OpenAI embedding model | `text-embedding-3-small` |
| `LLM_MODEL` | OpenAI chat model | `gpt-4o-mini` |
| `CHUNK_SIZE` | Document chunk size in characters | `1000` |
| `CHUNK_OVERLAP` | Chunk overlap in characters | `200` |
| `TOP_K` | Number of chunks to retrieve | `3` |
| `CORS_ORIGINS_STR` | Comma-separated CORS origins | `http://localhost:3000,http://localhost:5173` |

## Usage Examples

### Using Python requests

```python
import requests

# Upload a document
with open('document.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/upload',
        files={'file': f}
    )
    print(response.json())

# Ask a question
response = requests.post(
    'http://localhost:8000/ask',
    json={'question': 'What is this document about?'}
)
print(response.json())
```

### Using JavaScript/TypeScript (fetch)

```javascript
// Upload a document
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const uploadResponse = await fetch('http://localhost:8000/upload', {
  method: 'POST',
  body: formData
});
const uploadData = await uploadResponse.json();

// Ask a question
const askResponse = await fetch('http://localhost:8000/ask', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    question: 'What is the main topic?'
  })
});
const askData = await askResponse.json();
```

## Troubleshooting

### ModuleNotFoundError: No module named 'backend'

**Solution:** Make sure you're running the command from the project root directory and that `backend/__init__.py` exists.

### ValidationError: OPENAI_API_KEY Field required

**Solution:** 
1. Ensure your `.env` file exists in the project root
2. Check that `OPENAI_API_KEY` is set (without quotes)
3. Verify the `.env` file is in the correct location

### ChromaDB Compatibility Warning

If you see a warning about ChromaDB and Python 3.14 compatibility, it's safe to ignore. The functionality should still work correctly.

### Port Already in Use

If port 8000 is already in use, you can specify a different port:

```bash
python -m uvicorn backend.app.main:app --reload --port 8001
```

### CORS Issues

If you're getting CORS errors from your frontend, make sure to add your frontend URL to `CORS_ORIGINS_STR` in the `.env` file:

```env
CORS_ORIGINS_STR=http://localhost:3000,http://localhost:5173,http://your-frontend-url:port
```

## Development

### Code Structure

- **`backend/app/main.py`**: FastAPI application with all API endpoints
- **`backend/app/config.py`**: Configuration management using Pydantic Settings
- **`backend/app/rag.py`**: RAG service implementation (document processing, embeddings, vector search)
- **`backend/app/models.py`**: Pydantic models for request/response validation
- **`backend/app/utils.py`**: Utility functions for document text extraction

### Adding New Features

1. Document processing: Extend `backend/app/utils.py`
2. RAG logic: Modify `backend/app/rag.py`
3. API endpoints: Add routes in `backend/app/main.py`
4. Data models: Update `backend/app/models.py`

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Support

For issues and questions, please open an issue in the repository.
