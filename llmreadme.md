# LLM Gateway – Multi-Provider AI Chat API

A lightweight LLM Gateway built with **FastAPI** that provides a unified API for interacting with multiple Large Language Model (LLM) providers, including Ollama and Google Gemini.

The gateway handles provider selection, request routing, and persistent conversational memory, allowing clients to interact with different LLMs through a single API interface.

## 1. Project Overview

Different LLM providers have different APIs, request formats, and response structures.

This project solves that problem by introducing a centralized gateway between the client and LLM providers.

Instead of directly communicating with each provider, clients send requests to the gateway. The gateway selects the requested provider, prepares the conversation history, forwards the request, and returns the generated response.

### Key Features

- Unified API for multiple LLM providers.
- Provider-based request routing.
- Support for local models through Ollama.
- Support for cloud models through Google Gemini.
- Provider abstraction using object-oriented programming.
- Asynchronous HTTP requests.
- Persistent conversational memory using SQLite.
- Conversation management using unique conversation IDs.
- REST API documentation through FastAPI.

## 2. Architecture

```text
                 Client
                   |
                   v
            FastAPI Gateway
                   |
                   v
           Provider Registry
                   |
             +-----+-----+
             |           |
             v           v
          Ollama       Gemini
          Provider     Provider
             |           |
             v           v
         Local LLM    Gemini API
             |           |
             +-----+-----+
                   |
                   v
             Generated Response
                   |
                   v
              SQLite DB
          (Conversation Memory)
```

### How It Works

1. The client sends a chat request to the gateway.
2. The gateway identifies the requested provider.
3. It generates a conversation ID for a new conversation or reuses an existing one.
4. Previous conversation messages are retrieved from SQLite.
5. The current user message is added to the conversation context.
6. The selected provider generates a response.
7. Both user and assistant messages are stored in SQLite.
8. The gateway returns the response and conversation ID.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API development |
| Uvicorn | ASGI application server |
| HTTPX | Asynchronous HTTP communication |
| Pydantic | Request validation and schemas |
| SQLite | Persistent conversation storage |
| Ollama | Local LLM inference |
| Google Gemini API | Cloud-based LLM inference |
| python-dotenv | Environment variable loading |

## 4. Project Structure

```text
llm-gateway/
│
├── main.py
├── schema.py
├── .env
├── .gitignore
├── requirements.txt
│
├── database/
│   ├── __init__.py
│   ├── db.py
│   └── memory.db
│
└── providers/
    ├── __init__.py
    ├── base.py
    ├── ollama.py
    └── gemini.py
```

### File Responsibilities

**main.py**
- Initializes the FastAPI application.
- Maintains the provider registry.
- Handles health-check and chat endpoints.
- Retrieves conversation history.
- Routes requests to the selected provider.
- Saves conversation messages.

**schema.py**
- Defines the Pydantic request model.
- Validates incoming chat requests.
- Supports optional conversation IDs.

**providers/base.py**
- Defines the common provider interface.
- Uses an abstract base class to enforce a consistent method signature.

**providers/ollama.py**
- Communicates with the local Ollama server.
- Sends chat messages to the Ollama API.
- Extracts the generated response.

**providers/gemini.py**
- Communicates with the Google Gemini API.
- Converts conversation messages into Gemini's expected request format.
- Extracts the generated response.

**database/db.py**
- Creates the SQLite database and messages table.
- Stores user and assistant messages.
- Retrieves conversation history.
- Uses parameterized SQL queries.

## 5. API Endpoints

### Health Check

`GET /health`

Checks whether the gateway application is running.

Example response:

```json
{
  "status": "healthy",
  "service": "llm-gateway"
}
```

### Chat Completion

`POST /v1/chat`

Sends a message to the selected LLM provider.

Request body:

```json
{
  "provider": "ollama",
  "model": "your-ollama-model",
  "message": "Explain RAG in simple terms",
  "conversation_id": null
}
```

Supported providers:

- `ollama`
- `gemini`

For a new conversation, set `conversation_id` to `null` or omit it.

Example response:

```json
{
  "status": "success",
  "conversation_id": "conv_generated_unique_id",
  "provider": "ollama",
  "model": "your-ollama-model",
  "response": "RAG stands for Retrieval-Augmented Generation..."
}
```

To continue the conversation, send another request using the returned conversation ID.

Example:

```json
{
  "provider": "ollama",
  "model": "your-ollama-model",
  "message": "Can you give me an example?",
  "conversation_id": "conv_generated_unique_id"
}
```

The gateway retrieves previous messages associated with that conversation and sends them to the selected provider.

**Important:** Conversation history is shared at the gateway level, so the same conversation ID can be continued with another supported provider.

## 6. Persistent Conversational Memory

SQLite is used to persist conversation history.

### Database Schema

```sql
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### How Memory Works

Every conversation message is stored with:

- `id`: Unique message identifier.
- `conversation_id`: Identifies the conversation.
- `role`: Identifies whether the message came from the user or assistant.
- `content`: Stores the message text.
- `created_at`: Records when the message was created.

The gateway retrieves previous messages using the conversation ID and includes them in the next LLM request.

This provides persistent conversational memory across API requests and application restarts.

## 7. Provider Abstraction

The project uses an abstract base class to standardize communication with different LLM providers.

Both providers implement the same asynchronous interface:

```python
async def generate_response(
    self,
    model: str,
    messages: list[dict[str, str]]
) -> str:
    pass
```

The provider registry in `main.py` maps provider names to their respective implementations.

```python
providers = {
    "ollama": OllamaProvider(),
    "gemini": GeminiProvider()
}
```

This makes it easier to add new providers without significantly changing the main API logic.

## 8. Installation and Setup

### Prerequisites

- Python 3.10+
- Ollama installed (if using local models).
- A Google Gemini API key (if using Gemini).

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd llm-gateway
```

### Step 2: Create a Virtual Environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Keep your API key private. Never commit `.env` to GitHub.

### Step 5: Start Ollama (For Local Models)

Make sure Ollama is running and pull a model:

```bash
ollama pull llama3.2
```

Use an installed model name in your API requests.

### Step 6: Start the FastAPI Server

```bash
uvicorn main:app --reload
```

The gateway will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## 9. Concepts Practiced

This project provided practical experience with:

- REST API development.
- FastAPI application structure.
- Asynchronous programming using `async` and `await`.
- Asynchronous HTTP requests using HTTPX.
- Object-oriented programming.
- Abstract classes and provider interfaces.
- API integration with local and cloud LLMs.
- Request validation using Pydantic.
- Relational database fundamentals.
- SQL queries and parameterized statements.
- Persistent conversational memory.
- UUID-based conversation identification.
- Modular Python project architecture.

## 10. Current Limitations

This is a learning-focused implementation and is not yet production-ready.

Some improvements still needed:

- Automated unit and integration testing.
- Better exception handling and structured logging.
- Authentication and authorization.
- Rate limiting.
- Context window management.
- Token usage tracking.
- Request and response monitoring.
- Docker containerization.
- Production deployment.
- Security hardening.

## 11. Future Improvements

Planned extensions include:

1. Add automated testing with Pytest.
2. Implement API key authentication.
3. Add rate limiting and request validation.
4. Implement context window management.
5. Add Docker and Docker Compose.
6. Integrate Redis for caching.
7. Add streaming responses.
8. Track token usage and LLM costs.
9. Add RAG and retrieval capabilities.
10. Extend the gateway to support AI agents and tool calling.

## 12. Learning Outcome

The primary goal of this project was to understand how an LLM Gateway works internally and how different LLM providers can be integrated behind a common API.

Rather than building a chatbot tied to a single model, this project establishes a modular foundation that can be extended into more advanced AI engineering systems.

**Status:** Core LLM Gateway and persistent conversational memory implemented. Production hardening and advanced AI capabilities are future work.