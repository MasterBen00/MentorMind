# FastAPI Beginner-To-Mastery Guide Through MentorMind

This guide teaches FastAPI from scratch, using MentorMind as the real project you can study while learning. It assumes you are a beginner with FastAPI. It does not assume you already know backend architecture, HTTP, dependency injection, OpenAPI, SQLAlchemy integration, or production deployment.

The goal is not only to understand MentorMind. The goal is to become comfortable enough with FastAPI that you can build your own serious backend from a blank folder.

## How To Use This Guide

Read this guide in three passes:

1. First pass: read for the big picture. Do not try to memorize every term.
2. Second pass: open the referenced MentorMind files and compare the explanation with real code.
3. Third pass: do the practice tasks near the end. FastAPI becomes clear when you build small endpoints yourself.

Keep this terminal open while reading:

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-backend
```

Start the API while learning:

```powershell
python -m uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Then open:

```text
http://127.0.0.1:8000/docs
```

That Swagger UI page is one of your best FastAPI teachers because it shows how your Python types become live API documentation.

## Official FastAPI References Used

This guide is based on MentorMind's code and the official FastAPI docs:

- First steps: https://fastapi.tiangolo.com/tutorial/first-steps/
- Path parameters: https://fastapi.tiangolo.com/tutorial/path-params/
- Query parameters: https://fastapi.tiangolo.com/tutorial/query-params/
- Request bodies: https://fastapi.tiangolo.com/tutorial/body/
- Bigger applications and routers: https://fastapi.tiangolo.com/tutorial/bigger-applications/
- Dependencies: https://fastapi.tiangolo.com/reference/dependencies/
- Security first steps: https://fastapi.tiangolo.com/tutorial/security/first-steps/
- JWT and bearer tokens: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- File uploads: https://fastapi.tiangolo.com/tutorial/request-files/
- Background tasks: https://fastapi.tiangolo.com/tutorial/background-tasks/
- CORS: https://fastapi.tiangolo.com/tutorial/cors/
- Middleware: https://fastapi.tiangolo.com/tutorial/middleware/
- Testing dependency overrides: https://fastapi.tiangolo.com/advanced/testing-dependencies/
- Lifespan events: https://fastapi.tiangolo.com/advanced/events/
- WebSockets: https://fastapi.tiangolo.com/advanced/websockets/
- Direct responses: https://fastapi.tiangolo.com/advanced/response-directly/

## Project Files To Keep Open

These files are the most important for learning FastAPI through MentorMind:

| File | Why it matters |
| --- | --- |
| `app/main.py` | Creates the FastAPI app, adds middleware, includes routers, defines `/health`. |
| `app/api/v1/router.py` | Contains all API routes: auth, topics, lessons, quizzes, RAG, tutor, AI, jobs. |
| `app/auth/dependencies.py` | Shows bearer-token authentication as a dependency. |
| `app/db/session.py` | Shows database session creation as a dependency. |
| `app/core/config.py` | Shows settings loaded from environment variables. |
| `app/topics/schemas.py` | Shows Pydantic request and response models. |
| `app/topics/service.py` | Shows service-layer business logic called by routes. |
| `app/observability/middleware.py` | Shows custom middleware for latency, metrics, and rate limiting. |
| `tests/test_auth_topics.py` | Shows `TestClient` and dependency overrides. |

## Part 0: What You Need Before FastAPI

FastAPI sits at the intersection of Python, HTTP, JSON, type hints, and web architecture. If you are new, learn these ideas first.

### What Is A Backend?

A frontend is what the user interacts with in the browser. In MentorMind, that is the Vue app in `MentorMind-Web`.

A backend is the server-side application that receives requests, checks permissions, talks to the database, runs business logic, and sends responses. In MentorMind, that is the FastAPI app in `MentorMind-backend`.

When the learner clicks "Create" in the UI:

```text
Browser
  -> HTTP request
  -> FastAPI backend
  -> authentication check
  -> database write
  -> JSON response
  -> browser updates UI
```

### What Is An API?

API means Application Programming Interface. In web backends, an API is usually a set of URLs that clients can call.

Example MentorMind API endpoint:

```text
POST /api/v1/topics
```

That means:

- `POST`: create something.
- `/api/v1/topics`: the URL path.
- Request body: JSON describing the topic to create.
- Response body: JSON describing the created topic.

### What Is HTTP?

HTTP is the protocol browsers and APIs use to talk.

An HTTP request has:

- A method: `GET`, `POST`, `PATCH`, `DELETE`, etc.
- A URL: `/api/v1/topics`.
- Headers: metadata such as `Authorization` and `Content-Type`.
- Optional body: data sent to the server, often JSON.

An HTTP response has:

- A status code: `200`, `201`, `401`, `404`, `422`, etc.
- Headers: metadata returned by the server.
- Optional body: usually JSON for APIs.

### Common HTTP Methods

| Method | Meaning | MentorMind example |
| --- | --- | --- |
| `GET` | Read data. | `GET /api/v1/dashboard` |
| `POST` | Create data or run an action. | `POST /api/v1/topics` |
| `PATCH` | Update part of an existing record. | `PATCH /api/v1/resources/{resource_id}` |
| `DELETE` | Delete a record. | Not currently used in MentorMind. |

FastAPI does not force meanings onto methods, but good APIs use these conventions.

### Common HTTP Status Codes

| Code | Meaning | When you see it |
| --- | --- | --- |
| `200 OK` | Request succeeded. | Most successful reads and actions. |
| `201 Created` | A new resource was created. | `POST /api/v1/topics`. |
| `400 Bad Request` | Client sent invalid request. | General client errors. |
| `401 Unauthorized` | Missing or invalid authentication. | Dashboard without token. |
| `403 Forbidden` | Authenticated but not allowed. | Permission checks. |
| `404 Not Found` | Resource does not exist. | Missing topic or flashcard. |
| `422 Unprocessable Entity` | Validation failed. | Bad Pydantic input. |
| `429 Too Many Requests` | Rate limit hit. | MentorMind rate limit middleware. |
| `500 Internal Server Error` | Server bug or unexpected failure. | Exceptions not handled cleanly. |

### What Is JSON?

JSON is the common data format for APIs.

Example request body:

```json
{
  "title": "Kafka",
  "goal": "Learn Kafka in 2 weeks",
  "target_deadline_days": 14
}
```

Example response body:

```json
{
  "id": "6a33b9c0-880b-4e35-a413-7cb90bfa21e2",
  "title": "Kafka",
  "goal": "Learn Kafka in 2 weeks",
  "completion_percentage": 0,
  "nodes": []
}
```

FastAPI automatically converts many Python objects into JSON responses.

### What Are Type Hints?

FastAPI heavily uses Python type hints.

Example:

```python
def add(a: int, b: int) -> int:
    return a + b
```

The type hints say:

- `a` should be an integer.
- `b` should be an integer.
- The function returns an integer.

FastAPI uses type hints to:

- Validate incoming data.
- Convert strings from URLs into Python values.
- Generate OpenAPI docs.
- Serialize response models.
- Show request and response schemas in `/docs`.

This is one reason FastAPI feels "magical" at first. The magic is mostly type hints plus Pydantic.

## Part 1: The Smallest FastAPI App

Before MentorMind, understand the smallest possible FastAPI application.

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello FastAPI"}
```

Line by line:

```python
from fastapi import FastAPI
```

Imports the main FastAPI application class.

```python
app = FastAPI()
```

Creates the web application object. Uvicorn will serve this object.

```python
@app.get("/")
```

Registers a route. It means:

- When the server receives a `GET` request
- at the path `/`
- run the function below

```python
def read_root():
    return {"message": "Hello FastAPI"}
```

This function is called a path operation function. It returns a Python dictionary. FastAPI converts that dictionary into a JSON response.

### Running It

If this file were called `main.py`, you could run:

```powershell
uvicorn main:app --reload
```

Breakdown:

- `main`: Python file/module name.
- `app`: variable inside `main.py`.
- `--reload`: restart server when code changes.

MentorMind uses:

```powershell
python -m uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Breakdown:

- `python -m uv run`: runs inside the project's managed Python environment.
- `uvicorn`: ASGI server.
- `app.main`: Python module `app/main.py`.
- `app`: FastAPI object inside that module.
- `--host 127.0.0.1`: listen locally.
- `--port 8000`: API port.

### What Is ASGI?

ASGI means Asynchronous Server Gateway Interface. It is the modern Python standard that lets web servers run Python async web apps.

Simple mental model:

```text
Browser request
  -> Uvicorn, the ASGI server
  -> FastAPI, the ASGI app
  -> your route function
  -> response
```

FastAPI does not directly listen on a network port. Uvicorn listens on the port and calls FastAPI.

## Part 2: MentorMind's FastAPI App

MentorMind's app starts in:

```text
MentorMind-backend/app/main.py
```

Current code:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.observability.middleware import ObservabilityMiddleware, RateLimitMiddleware


def create_app() -> FastAPI:
    app = FastAPI(
        title="MentorMind API",
        version="0.1.0",
        description="AI learning coach with persistent learner memory.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(ObservabilityMiddleware)
    app.add_middleware(RateLimitMiddleware)
    app.include_router(api_router, prefix="/api/v1")

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "mentormind-api"}

    return app


app = create_app()
```

### Why MentorMind Uses `create_app()`

Beginners often write:

```python
app = FastAPI()
```

That is fine for a tiny app. MentorMind uses an app factory:

```python
def create_app() -> FastAPI:
    ...
    return app
```

Benefits:

- Tests can create a fresh app.
- Middleware is registered in one place.
- Routers are registered in one place.
- Future startup/shutdown logic has a natural home.
- The code is easier to reason about than scattered global setup.

### What The FastAPI Constructor Does

```python
app = FastAPI(
    title="MentorMind API",
    version="0.1.0",
    description="AI learning coach with persistent learner memory.",
)
```

These values appear in the generated API docs:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`
- `http://127.0.0.1:8000/openapi.json`

FastAPI automatically builds OpenAPI documentation from:

- Route paths.
- HTTP methods.
- Function parameters.
- Pydantic request models.
- Pydantic response models.
- Tags.
- Status codes.

### The Health Route

```python
@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "mentormind-api"}
```

This is a simple endpoint used by humans, tests, deployment platforms, and uptime monitors.

Important details:

- It is registered directly on `app`, not on `api_router`.
- Its URL is `/health`, not `/api/v1/health`.
- It returns a dictionary.
- The return type `dict[str, str]` helps documentation and editors.

Call it:

```powershell
Invoke-WebRequest http://127.0.0.1:8000/health
```

Expected JSON:

```json
{
  "status": "ok",
  "service": "mentormind-api"
}
```

## Part 3: CORS, Middleware, And The Request Pipeline

### What Is CORS?

CORS means Cross-Origin Resource Sharing.

An origin is:

```text
scheme + host + port
```

These are different origins:

```text
http://127.0.0.1:5173
http://127.0.0.1:8000
```

MentorMind frontend runs on port `5173`. Backend runs on port `8000`. Because those are different origins, the browser asks the backend: "Is this frontend allowed to call you?"

MentorMind answers through CORS middleware:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Meaning:

- `allow_origins`: which frontend URLs are allowed.
- `allow_credentials=True`: allow cookies/auth-like browser credentials. MentorMind mostly uses bearer tokens, but this is still configured.
- `allow_methods=["*"]`: allow all HTTP methods.
- `allow_headers=["*"]`: allow all request headers, including `Authorization`.

Beginner mistake:

If CORS is wrong, the backend might be working, but the browser still blocks the frontend request. Check browser console errors and `settings.cors_origins`.

### What Is Middleware?

Middleware is code that runs around every request.

Request flow:

```text
request
  -> middleware
  -> route
  -> middleware
  -> response
```

MentorMind has two custom middleware classes:

```text
app/observability/middleware.py
```

### Observability Middleware

```python
class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        started = time.perf_counter()
        response = await call_next(request)
        latency_ms = (time.perf_counter() - started) * 1000
        response.headers["X-Request-Latency-Ms"] = f"{latency_ms:.2f}"
        metrics.record(latency_ms, response.status_code)
        return response
```

Line by line:

- `dispatch` runs for each request.
- `started = time.perf_counter()` stores the start time.
- `response = await call_next(request)` sends the request to the next middleware or route.
- It calculates latency.
- It adds an `X-Request-Latency-Ms` response header.
- It records metrics.
- It returns the response.

This is useful because every endpoint gets timing information without repeating timing code inside every route.

### Rate Limit Middleware

```python
class RateLimitMiddleware(BaseHTTPMiddleware):
    ...
    async def dispatch(self, request: Request, call_next):
        ...
        if len(window) >= settings.rate_limit_requests:
            return Response("Rate limit exceeded", status_code=status.HTTP_429_TOO_MANY_REQUESTS)
        ...
        return await call_next(request)
```

This protects the API from too many requests from the same client in a time window.

Beginner note:

MentorMind's rate limiter is process-local. It is useful for local and simple deployments. At scale, use Redis or an API gateway so rate limits work across multiple server instances.

## Part 4: Routing With `APIRouter`

Tiny FastAPI apps can put all routes in `main.py`. Real apps should split routes across files.

MentorMind uses:

```python
from fastapi import APIRouter

api_router = APIRouter()
```

File:

```text
app/api/v1/router.py
```

Then `app/main.py` includes it:

```python
app.include_router(api_router, prefix="/api/v1")
```

That prefix means:

```python
@api_router.get("/dashboard")
```

becomes:

```text
GET /api/v1/dashboard
```

### Why Use Routers?

Routers help you:

- Split routes into modules.
- Apply prefixes like `/api/v1`.
- Group routes with tags.
- Reuse dependencies.
- Keep `main.py` small.

FastAPI's router concept is similar to Flask blueprints or Express routers.

### Anatomy Of A Path Operation

Example:

```python
@api_router.post("/topics", response_model=TopicRead, status_code=status.HTTP_201_CREATED, tags=["topics"])
def create_topic(
    payload: TopicCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TopicRead:
    return TopicService(db).create_topic(current_user, payload)
```

Break it down:

```python
@api_router.post("/topics", ...)
```

This says:

- Register an HTTP `POST` route.
- Path is `/topics` inside the router.
- Full path is `/api/v1/topics`.

```python
response_model=TopicRead
```

This says:

- The response should be shaped like `TopicRead`.
- FastAPI will serialize the return value using that schema.
- Extra fields can be filtered out.
- Swagger docs will show the response schema.

```python
status_code=status.HTTP_201_CREATED
```

This says:

- Successful creation should return `201`, not default `200`.
- `status.HTTP_201_CREATED` is clearer than writing `201`.

```python
tags=["topics"]
```

This organizes Swagger docs into a "topics" section.

```python
payload: TopicCreate
```

This tells FastAPI:

- Read JSON from request body.
- Validate it as `TopicCreate`.
- Pass a Python `TopicCreate` object into the function.

```python
current_user: Annotated[User, Depends(get_current_user)]
```

This tells FastAPI:

- Before running the route, call `get_current_user`.
- Put the returned `User` object into `current_user`.

```python
db: Annotated[Session, Depends(get_db)]
```

This tells FastAPI:

- Before running the route, call `get_db`.
- Put the returned SQLAlchemy session into `db`.

```python
return TopicService(db).create_topic(current_user, payload)
```

The route itself stays thin. Business logic lives in `TopicService`.

### MentorMind Route Map

These are the main route groups in `app/api/v1/router.py`:

| Group | Example route | Purpose |
| --- | --- | --- |
| Auth | `POST /auth/magic-link` | Request login link. |
| Auth | `POST /auth/verify` | Verify login token and return access token. |
| Users | `GET /me` | Return current user. |
| Dashboard | `GET /dashboard` | Return learner summary and topics. |
| Topics | `POST /topics` | Create a topic and roadmap. |
| Topics | `PATCH /topics/{topic_id}/nodes/{node_id}` | Update knowledge node progress. |
| Lessons | `POST /topics/{topic_id}/lessons/generate` | Generate a lesson. |
| Quizzes | `GET /topics/{topic_id}/quizzes/generate` | Generate quiz questions. |
| Flashcards | `POST /topics/{topic_id}/flashcards/generate` | Generate review cards. |
| Study plans | `POST /topics/{topic_id}/study-plans` | Generate study milestones. |
| Resources | `GET /topics/{topic_id}/resources` | Recommend learning resources. |
| RAG | `POST /rag/documents` | Ingest pasted text. |
| RAG | `POST /rag/upload` | Upload and extract a document. |
| RAG | `POST /rag/upload/jobs` | Start a background upload job. |
| RAG | `POST /rag/search` | Search stored chunks. |
| Tutor | `POST /tutor/chat` | Ask a memory-aware tutor question. |
| Memory | `GET /memory/summary` | Summarize learner memory. |
| AI | `POST /ai/learning-workflow` | Run LangGraph learning workflow. |
| System | `GET /metrics` | Read process-local API metrics. |
| System | `GET /integrations/validate` | Validate configured integrations. |

## Part 5: Path Parameters, Query Parameters, And Body Parameters

FastAPI decides where a parameter comes from based on its name, type, and default value.

### Path Parameters

A path parameter is part of the URL path.

Example:

```python
@api_router.get("/topics/{topic_id}", response_model=TopicRead)
def get_topic(topic_id: UUID, ...):
    ...
```

URL:

```text
GET /api/v1/topics/6a33b9c0-880b-4e35-a413-7cb90bfa21e2
```

FastAPI sees `{topic_id}` in the route path and sees a function parameter named `topic_id`.

Because the type is `UUID`, FastAPI:

- Reads the string from the URL.
- Converts it into a Python `UUID`.
- Returns `422` if it is not a valid UUID.

Beginner mistake:

This route:

```python
@api_router.get("/topics/{topic_id}")
def get_topic(id: UUID):
    ...
```

will not work as expected because the route says `{topic_id}`, but the function parameter is named `id`. Names matter.

### Query Parameters

A query parameter comes after `?` in the URL.

MentorMind example:

```python
@api_router.get("/providers/search", response_model=list[ProviderSearchResponse], tags=["providers"])
def search_learning_providers(
    query: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ProviderSearchResponse]:
    return ProviderService().search_all(query)
```

URL:

```text
GET /api/v1/providers/search?query=Kafka
```

FastAPI sees:

- `query` is not in the route path.
- It is a simple type, `str`.
- Therefore it is a query parameter.

If a required query parameter is missing, FastAPI returns `422`.

Optional query parameter example:

```python
def search(query: str | None = None):
    ...
```

This means `query` is optional.

Required query parameter example:

```python
def search(query: str):
    ...
```

No default means required.

### Request Body Parameters

A request body is JSON sent by the client.

MentorMind example:

```python
@api_router.post("/topics", response_model=TopicRead)
def create_topic(payload: TopicCreate, ...):
    ...
```

`TopicCreate` is a Pydantic model:

```python
class TopicCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    goal: str | None = None
    target_deadline_days: int | None = Field(default=None, ge=1, le=365)
```

FastAPI sees `payload: TopicCreate` and understands:

- Read JSON body.
- Validate the JSON with Pydantic.
- Create a `TopicCreate` object.
- Pass that object to the route.

Valid request:

```json
{
  "title": "Kafka",
  "goal": "Learn Kafka in 2 weeks",
  "target_deadline_days": 14
}
```

Invalid request:

```json
{
  "title": "K",
  "target_deadline_days": 500
}
```

Why invalid:

- `title` is shorter than 2 characters.
- `target_deadline_days` is greater than 365.

FastAPI returns `422 Unprocessable Entity` with details.

### Mixing Path, Query, Body, And Dependencies

This route uses all the important categories:

```python
@api_router.patch("/topics/{topic_id}/nodes/{node_id}", response_model=KnowledgeNodeRead)
def update_knowledge_node(
    topic_id: UUID,
    node_id: UUID,
    payload: KnowledgeNodeUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> KnowledgeNodeRead:
    ...
```

FastAPI reads:

- `topic_id` from the path.
- `node_id` from the path.
- `payload` from the JSON body.
- `current_user` from dependency injection.
- `db` from dependency injection.

That is a central FastAPI skill: understanding where each function parameter comes from.

### File Parameters

MentorMind file upload route:

```python
@api_router.post("/rag/upload", response_model=DocumentRead, tags=["rag"])
async def upload_document(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
) -> DocumentRead:
    data = await file.read()
    ...
```

`UploadFile` means:

- The client sends a file using `multipart/form-data`.
- FastAPI gives you an object with metadata and file-reading methods.
- `await file.read()` reads the uploaded bytes.

`File()` tells FastAPI this parameter comes from a file upload, not JSON.

MentorMind has `python-multipart` in `pyproject.toml` because FastAPI needs it for form/file parsing.

## Part 6: Pydantic Models

FastAPI uses Pydantic for validation and serialization.

Think of Pydantic models as typed contracts.

Request model:

- What the client is allowed to send.

Response model:

- What the API promises to return.

### Basic Pydantic Model

```python
from pydantic import BaseModel


class TopicCreate(BaseModel):
    title: str
    goal: str | None = None
```

This means:

- `title` is required.
- `title` must be a string.
- `goal` is optional.
- If `goal` is missing, it becomes `None`.

### Validation With `Field`

MentorMind example:

```python
class TopicCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    goal: str | None = None
    target_deadline_days: int | None = Field(default=None, ge=1, le=365)
```

`Field` adds validation rules:

- `min_length=2`: string must be at least 2 characters.
- `max_length=160`: string must not exceed 160 characters.
- `ge=1`: greater than or equal to 1.
- `le=365`: less than or equal to 365.

These rules affect:

- Runtime validation.
- Error responses.
- OpenAPI docs.
- Swagger UI forms.

### Special Types

MentorMind uses:

```python
from uuid import UUID
from pydantic import EmailStr
```

`UUID` validates IDs like:

```text
6a33b9c0-880b-4e35-a413-7cb90bfa21e2
```

`EmailStr` validates emails:

```python
class MagicLinkRequest(BaseModel):
    email: EmailStr
```

Request:

```json
{
  "email": "learner@example.com"
}
```

Invalid:

```json
{
  "email": "not-an-email"
}
```

FastAPI returns `422`.

### Nested Response Models

MentorMind topic response:

```python
class KnowledgeNodeRead(BaseModel):
    id: UUID
    parent_id: UUID | None
    title: str
    status: str
    mastery_level: float
    sort_order: int

    model_config = {"from_attributes": True}


class TopicRead(BaseModel):
    id: UUID
    title: str
    goal: str | None
    status: str
    mastery_level: float
    confidence_score: float
    completion_percentage: float
    nodes: list[KnowledgeNodeRead] = []

    model_config = {"from_attributes": True}
```

`TopicRead` contains:

```python
nodes: list[KnowledgeNodeRead]
```

That means the JSON response includes a list of nested knowledge nodes.

### `from_attributes`

MentorMind often returns SQLAlchemy model objects from services. Pydantic needs to know it can read attributes from objects, not only dictionary keys.

```python
model_config = {"from_attributes": True}
```

Without this, Pydantic may not know how to serialize SQLAlchemy objects cleanly.

### Request Schema Versus Response Schema

Do not use the same model for everything.

Create model:

```python
class TopicCreate(BaseModel):
    title: str
    goal: str | None = None
```

Read model:

```python
class TopicRead(BaseModel):
    id: UUID
    title: str
    goal: str | None
    completion_percentage: float
```

Why separate them?

- Client should not send `id`; database creates it.
- Client should not send `completion_percentage`; backend calculates it.
- Response should include fields the client needs to render UI.
- Request should only include fields the client is allowed to control.

This separation is an important professional API design habit.

## Part 7: Dependency Injection

Dependency injection is one of the most important FastAPI concepts.

Plain English:

A dependency is something your route needs, but should not manually create every time.

Examples:

- Database session.
- Current authenticated user.
- Settings.
- API client.
- Permission checker.

FastAPI dependency injection lets you write:

```python
db: Annotated[Session, Depends(get_db)]
```

instead of:

```python
db = SessionLocal()
try:
    ...
finally:
    db.close()
```

inside every route.

### Basic Dependency Example

```python
from fastapi import Depends


def get_message() -> str:
    return "hello"


@app.get("/demo")
def demo(message: Annotated[str, Depends(get_message)]):
    return {"message": message}
```

FastAPI calls `get_message()` and passes the result to `message`.

### Why Use `Annotated`

MentorMind uses:

```python
from typing import Annotated

db: Annotated[Session, Depends(get_db)]
```

This means:

- The actual Python type is `Session`.
- Extra FastAPI metadata says "get this value from `Depends(get_db)`."

This is the modern recommended style.

### Database Dependency

MentorMind file:

```text
app/db/session.py
```

Code:

```python
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

This is a generator dependency.

How it works:

1. Request starts.
2. FastAPI calls `get_db()`.
3. `SessionLocal()` creates a database session.
4. `yield db` gives the session to the route.
5. Route and services use the session.
6. Response is completed.
7. Code after `yield` runs.
8. `db.close()` closes the session.

This gives you one database session per request.

### Authentication Dependency

MentorMind file:

```text
app/auth/dependencies.py
```

Code:

```python
bearer_scheme = HTTPBearer(auto_error=True)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    return AuthService(db).authenticate_bearer(credentials.credentials)
```

This dependency has dependencies of its own:

```text
get_current_user
  -> bearer_scheme
  -> get_db
```

FastAPI can build a dependency tree.

Request:

```http
GET /api/v1/dashboard
Authorization: Bearer eyJhbGciOi...
```

FastAPI:

1. Calls `bearer_scheme` to parse the `Authorization` header.
2. Calls `get_db` to get a database session.
3. Calls `get_current_user`.
4. `AuthService` validates the token.
5. Route receives `current_user`.

### Dependency Caching

Within one request, FastAPI normally caches dependency results.

If two dependencies need `get_db`, FastAPI does not need to create endless sessions. It reuses the result for that request unless configured otherwise.

This is why dependency injection scales nicely as your app grows.

### When To Use Dependencies

Use dependencies for:

- Authentication.
- Authorization.
- Database sessions.
- Shared query filters.
- Pagination parameters.
- Current tenant/workspace.
- External clients.
- Request-specific context.

Do not use dependencies for:

- Every tiny pure function.
- Business logic that belongs in services.
- Code that makes route signatures impossible to read.

In MentorMind, a good pattern is:

```python
def route(payload, current_user=Depends(...), db=Depends(...)):
    return SomeService(db).do_work(current_user, payload)
```

That keeps routes readable.

## Part 8: Authentication And Authorization

Authentication means: who are you?

Authorization means: what are you allowed to do?

MentorMind authentication flow:

```text
1. User enters email.
2. Frontend calls POST /api/v1/auth/magic-link.
3. Backend creates a magic-link token.
4. Local mode auto-verifies; production sends email through Resend.
5. Frontend calls POST /api/v1/auth/verify.
6. Backend returns JWT bearer token.
7. Frontend stores token.
8. Future requests include Authorization: Bearer <token>.
```

### Request Magic Link

Route:

```python
@api_router.post("/auth/magic-link", response_model=MagicLinkRequested, tags=["auth"])
async def request_magic_link(payload: MagicLinkRequest, db: Annotated[Session, Depends(get_db)]) -> MagicLinkRequested:
    dev_link = await AuthService(db).request_magic_link(str(payload.email))
    return MagicLinkRequested(message="Magic link requested", dev_magic_link=dev_link)
```

Concepts used:

- `POST` route.
- Pydantic request body.
- Database dependency.
- Async route because email sending may involve async I/O.
- Pydantic response model.

### Verify Magic Link

```python
@api_router.post("/auth/verify", response_model=AuthSession, tags=["auth"])
def verify_magic_link(payload: MagicLinkVerify, db: Annotated[Session, Depends(get_db)]) -> AuthSession:
    user, access_token = AuthService(db).verify_magic_link(payload.token)
    return AuthSession(access_token=access_token, user=user)
```

Response model:

```python
class AuthSession(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
```

The frontend stores `access_token`.

### Bearer Token

Bearer token requests look like this:

```http
Authorization: Bearer <token>
```

MentorMind uses:

```python
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer_scheme = HTTPBearer(auto_error=True)
```

`HTTPBearer` extracts credentials from the header.

`auto_error=True` means FastAPI automatically returns an auth error if the header is missing or malformed.

### Protecting Routes

Route:

```python
@api_router.get("/dashboard", response_model=DashboardSummary, tags=["dashboard"])
def dashboard(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DashboardSummary:
    return TopicService(db).dashboard(current_user)
```

This route is protected because it requires:

```python
current_user: Annotated[User, Depends(get_current_user)]
```

If the token is missing or invalid, `get_current_user` raises an error before the route runs.

### `HTTPException`

Services raise FastAPI exceptions:

```python
raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")
```

FastAPI turns that into a JSON error response:

```json
{
  "detail": "Invalid access token"
}
```

with status code `401`.

### Auth Features Not Used Here

MentorMind does not currently use:

- `OAuth2PasswordBearer`.
- OAuth2 scopes.
- Refresh tokens.
- Role-based access control.
- Cookie sessions.
- CSRF protection.

Those are important to learn later. MentorMind's current model is simpler: passwordless login plus bearer JWT access tokens.

## Part 9: SQLAlchemy And Database Integration

FastAPI does not include a built-in ORM. You choose your database library.

MentorMind uses:

- SQLAlchemy for ORM and sessions.
- Alembic for migrations.
- PostgreSQL with PGVector support in Docker.
- SQLite in tests.

### Engine

File:

```text
app/db/session.py
```

Code:

```python
engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=connect_args)
```

The engine manages database connections.

`pool_pre_ping=True` helps detect stale database connections.

### SessionLocal

```python
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
```

This creates a session factory.

Each request gets a session:

```python
db = SessionLocal()
```

The session is used to:

- Query rows.
- Add models.
- Commit transactions.
- Refresh objects.
- Roll back on errors when needed.

### Database Session Per Request

FastAPI dependency:

```python
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

This avoids opening a database connection globally and forgetting to close it.

### Service Layer

Routes should not become giant.

MentorMind route:

```python
return TopicService(db).create_topic(current_user, payload)
```

The route handles HTTP concerns:

- Request model.
- Auth dependency.
- DB dependency.
- Response model.

The service handles business logic:

- Create topic.
- Create roadmap nodes.
- Calculate completion.
- Commit to database.

This separation makes testing and maintenance easier.

### Alembic Migrations

FastAPI does not manage database schema by itself.

MentorMind uses Alembic.

Common commands:

```powershell
python -m uv run alembic upgrade head
```

This applies all migrations.

Docker Compose backend startup runs:

```shell
alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

That means the backend applies migrations before starting the API.

### Beginner Database Mistakes

Avoid:

- Creating a new engine inside every route.
- Forgetting to close sessions.
- Returning raw SQLAlchemy objects without response models.
- Mixing too much HTTP logic into database services.
- Changing SQLAlchemy models but forgetting an Alembic migration.
- Using SQLite behavior as proof PostgreSQL will behave the same way.

## Part 10: `def` Versus `async def`

FastAPI supports both normal functions and async functions.

Normal:

```python
def read_me(...):
    return current_user
```

Async:

```python
async def generate_lesson(...):
    return await LessonService(db).generate(...)
```

### When To Use `def`

Use normal `def` when your route mostly does synchronous work:

- Sync SQLAlchemy calls.
- CPU-ish calculations.
- Simple service calls.

FastAPI can run normal route functions in a threadpool.

### When To Use `async def`

Use `async def` when you need to `await` async I/O:

- Async HTTP calls.
- Async model calls.
- Async file reads.
- Async database library.
- Async service methods.

MentorMind uses async for routes that call async services:

```python
async def generate_lesson(...):
    return await LessonService(db).generate(...)
```

### Important Warning

An `async def` route runs on the event loop. If you do heavy blocking work directly inside it, you can slow down other requests.

Examples of blocking work:

- Large CPU-bound parsing.
- Long sync database calls at high scale.
- Slow sync HTTP calls.

MentorMind is acceptable for the current project, but at larger scale you would consider:

- Async SQLAlchemy.
- Moving heavy extraction to workers.
- Using queues for long model calls.
- Running CPU-heavy work outside the request path.

Simple rule:

If you write `async def`, be careful not to hide slow blocking code inside it.

## Part 11: File Uploads

MentorMind supports PDF, DOCX, TXT, Markdown, and raw text ingestion.

FastAPI upload route:

```python
@api_router.post("/rag/upload", response_model=DocumentRead, tags=["rag"])
async def upload_document(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
) -> DocumentRead:
    data = await file.read()
    text_content = DocumentExtractionService().extract(
        file.filename or "upload.txt",
        file.content_type or "text/plain",
        data,
    )
    return await RagService(db).ingest_text(
        current_user,
        file.filename or "upload.txt",
        file.content_type or "application/octet-stream",
        text_content,
    )
```

Important concepts:

- `UploadFile` gives access to file metadata and contents.
- `File()` tells FastAPI to expect a multipart file.
- `await file.read()` reads bytes.
- `file.filename` may be missing, so code provides a fallback.
- `file.content_type` may be missing or unreliable, so code provides a fallback.

### Why `UploadFile` Instead Of `bytes`

FastAPI can also accept:

```python
file: Annotated[bytes, File()]
```

But `UploadFile` is usually better for real files because it provides:

- File name.
- Content type.
- File-like interface.
- Better handling for larger uploads.

### Production Upload Concerns

For serious upload systems, add:

- File size limits.
- Extension validation.
- Content-type validation.
- Virus scanning if needed.
- Object storage such as S3.
- Background extraction workers.
- User-visible job status.

MentorMind already has a background job route for upload processing.

## Part 12: Background Tasks

FastAPI has `BackgroundTasks` for work that can happen after returning a response.

MentorMind route:

```python
@api_router.post("/rag/upload/jobs", response_model=JobRead, tags=["rag"])
async def upload_document_job(
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
) -> JobRead:
    data = await file.read()
    job = JobService(db).create(current_user, "rag_upload", {"filename": file.filename or "upload.txt"})
    background_tasks.add_task(
        _process_upload_job,
        job.id,
        current_user.id,
        file.filename or "upload.txt",
        file.content_type or "application/octet-stream",
        data,
    )
    return job
```

Flow:

```text
1. User uploads file.
2. API reads bytes.
3. API creates a job record.
4. API schedules background task.
5. API returns job immediately.
6. Background task extracts and ingests document.
7. Frontend can poll /jobs/{job_id}.
```

### When BackgroundTasks Are Good

Use FastAPI `BackgroundTasks` for:

- Sending a simple email after response.
- Writing small logs.
- Triggering small post-response work.
- Lightweight local workflows.

### When BackgroundTasks Are Not Enough

Use a real worker queue when:

- Work may take minutes.
- Work must survive process restarts.
- You run multiple backend instances.
- You need retries.
- You need scheduling.
- You need separate worker scaling.

Examples:

- Celery.
- Dramatiq.
- RQ.
- Arq.
- Cloud task queues.

MentorMind's background task model is good for Phase 2 style local/product validation. Production-scale document extraction and model calls should eventually move to real workers.

## Part 13: Response Models And Serialization

FastAPI routes often return Python objects, but clients receive JSON.

Example:

```python
@api_router.get("/topics", response_model=list[TopicRead])
def list_topics(...):
    return TopicService(db).list_topics(current_user)
```

If `TopicService` returns SQLAlchemy model objects, FastAPI uses `TopicRead` to serialize them.

Benefits:

- Clients get predictable JSON.
- Sensitive internal fields are not leaked.
- Docs show accurate response shape.
- Tests can rely on stable API contracts.

### Response Model Filtering

Suppose a database user model has:

```python
hashed_password: str
```

You should never return that to the frontend.

Use:

```python
class UserRead(BaseModel):
    id: UUID
    email: str
    display_name: str | None
```

Then:

```python
@api_router.get("/me", response_model=UserRead)
def read_me(...):
    return current_user
```

The response model controls what goes out.

### Returning Pydantic Models Directly

MentorMind sometimes returns Pydantic response objects:

```python
return MagicLinkRequested(message="Magic link requested", dev_magic_link=dev_link)
```

This is also fine. FastAPI serializes it.

## Part 14: Errors And Exceptions

FastAPI has a clean error system.

### Raising `HTTPException`

Example from services:

```python
raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
```

FastAPI response:

```json
{
  "detail": "Topic not found"
}
```

Status:

```text
404
```

### Why Services Raise HTTPException In MentorMind

In a strict architecture, services might raise domain exceptions and routes might translate them to HTTP responses.

MentorMind keeps things simpler:

- Services raise `HTTPException`.
- Routes stay thin.
- FastAPI handles the response.

For this project size, that is acceptable and easy to understand.

### Validation Errors

You do not manually raise validation errors for normal schema problems.

If client sends:

```json
{
  "title": "K",
  "target_deadline_days": 999
}
```

FastAPI and Pydantic automatically return `422`.

### Common Error Design Rules

Good API errors should be:

- Specific enough to debug.
- Not so detailed that they leak secrets.
- Consistent across endpoints.
- Covered by tests.

Avoid:

```python
except Exception:
    return {"error": "something failed"}
```

That hides useful status codes and makes clients harder to write.

## Part 15: Settings And Environment Variables

MentorMind uses `pydantic-settings`.

File:

```text
app/core/config.py
```

Code:

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "local"
    database_url: str = "sqlite+pysqlite:///./mentormind.db"
    jwt_secret_key: str = "change-me-in-production-with-at-least-32-bytes"
    frontend_url: str = "http://localhost:5173"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"])
```

This means settings can come from:

- Defaults in code.
- `.env` file.
- Real environment variables.

### Cached Settings

```python
@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
```

`lru_cache` prevents repeatedly reparsing environment variables.

### Why Settings Matter

Never hardcode production secrets or hostnames.

Good:

```python
settings.database_url
settings.jwt_secret_key
settings.resend_api_key
```

Bad:

```python
DATABASE_URL = "postgresql://prod-user:prod-password@..."
```

### Important MentorMind Settings

| Setting | Purpose |
| --- | --- |
| `app_env` | Controls local behavior like auto-verifying magic links. |
| `database_url` | SQLAlchemy database connection URL. |
| `jwt_secret_key` | Secret for signing JWT tokens. |
| `frontend_url` | Used to build login links. |
| `cors_origins` | Browser origins allowed to call backend. |
| `resend_api_key` | Enables production email delivery. |
| `ollama_base_url` | Local or hosted Ollama endpoint. |
| `rate_limit_requests` | Request count allowed per time window. |

## Part 16: Testing FastAPI

FastAPI includes excellent testing support through Starlette's `TestClient`.

MentorMind test file:

```text
tests/test_auth_topics.py
```

### Basic TestClient Pattern

```python
from fastapi.testclient import TestClient
from app.main import create_app

app = create_app()
client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
```

No real server needs to be running. `TestClient` calls the app in memory.

### MentorMind Test Fixture

```python
@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    app = create_app()
    ...
```

This creates:

- In-memory SQLite database.
- Test SQLAlchemy session factory.
- Fresh FastAPI app.
- Test client.

### Dependency Overrides

This is a crucial FastAPI testing concept:

```python
app.dependency_overrides[get_db] = override_get_db
```

The production route says:

```python
db: Annotated[Session, Depends(get_db)]
```

During tests, FastAPI calls `override_get_db` instead of real `get_db`.

That lets tests use an in-memory database without changing route code.

### Testing Auth Flow

MentorMind helper:

```python
def login(client: TestClient) -> str:
    response = client.post("/api/v1/auth/magic-link", json={"email": "learner@example.com"})
    assert response.status_code == 200
    dev_link = response.json()["dev_magic_link"]
    token = dev_link.split("token=")[1]
    verify = client.post("/api/v1/auth/verify", json={"token": token})
    assert verify.status_code == 200
    return verify.json()["access_token"]
```

Then tests use:

```python
headers = {"Authorization": f"Bearer {access_token}"}
```

This tests the same flow the frontend uses.

### What To Test In FastAPI Apps

At minimum:

- Auth required routes return `401` without token.
- Create routes validate input.
- Read routes return expected shape.
- Not-found cases return `404`.
- Forbidden cases return `403` if you have permissions.
- Background job routes return job IDs.
- File upload routes accept valid files.
- Error cases do not leak internal details.

Run tests:

```powershell
python -m uv run pytest
```

## Part 17: OpenAPI, Swagger, And Docs

FastAPI automatically generates OpenAPI.

Open:

```text
http://127.0.0.1:8000/docs
```

You can:

- See all endpoints.
- See tags.
- See request schemas.
- See response schemas.
- Try endpoints directly.
- Authorize with bearer token.

OpenAPI JSON:

```text
http://127.0.0.1:8000/openapi.json
```

Tools can use that JSON to generate:

- API clients.
- SDKs.
- documentation.
- test fixtures.

### What Improves Docs

These improve FastAPI docs:

```python
response_model=TopicRead
status_code=status.HTTP_201_CREATED
tags=["topics"]
```

Pydantic field constraints also show up:

```python
title: str = Field(min_length=2, max_length=160)
```

### Beginner Habit

Whenever you add or change a route:

1. Start the API.
2. Open `/docs`.
3. Confirm the route appears where expected.
4. Confirm request and response schemas make sense.
5. Try a valid request.
6. Try an invalid request.

This catches many beginner mistakes quickly.

## Part 18: MentorMind Route Walkthroughs

This section walks through real MentorMind flows as a beginner.

### Flow 1: Create A Topic

Frontend sends:

```http
POST /api/v1/topics
Authorization: Bearer <token>
Content-Type: application/json
```

Body:

```json
{
  "title": "Kafka",
  "goal": "Learn Kafka in 2 weeks",
  "target_deadline_days": 14
}
```

Route:

```python
@api_router.post("/topics", response_model=TopicRead, status_code=status.HTTP_201_CREATED, tags=["topics"])
def create_topic(
    payload: TopicCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TopicRead:
    return TopicService(db).create_topic(current_user, payload)
```

FastAPI does:

1. Match `POST /api/v1/topics`.
2. Parse JSON body as `TopicCreate`.
3. Validate title and target days.
4. Parse `Authorization` header through `get_current_user`.
5. Create database session through `get_db`.
6. Run route function.
7. Serialize result as `TopicRead`.
8. Return `201 Created`.

### Flow 2: Read Dashboard

Frontend sends:

```http
GET /api/v1/dashboard
Authorization: Bearer <token>
```

Route:

```python
@api_router.get("/dashboard", response_model=DashboardSummary, tags=["dashboard"])
def dashboard(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DashboardSummary:
    return TopicService(db).dashboard(current_user)
```

No body. No path parameter. No query parameter.

It only needs:

- Current user.
- Database session.

### Flow 3: Generate Lesson

Route:

```python
@api_router.post("/topics/{topic_id}/lessons/generate", response_model=LessonRead, tags=["lessons"])
async def generate_lesson(
    topic_id: UUID,
    payload: LessonCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> LessonRead:
    return await LessonService(db).generate(current_user, topic_id, payload.concept, payload.visual_mode)
```

This route combines:

- Path parameter: `topic_id`.
- Body: `LessonCreateRequest`.
- Auth dependency.
- DB dependency.
- Async AI service.
- Pydantic response model.

### Flow 4: Upload A Document

Request is not JSON. It is `multipart/form-data`.

Route:

```python
file: Annotated[UploadFile, File()]
```

FastAPI knows:

- Look for an uploaded file field named `file`.
- Give the route an `UploadFile`.

Test example:

```python
upload = client.post(
    "/api/v1/rag/upload",
    files={"file": ("notes.md", b"Kafka consumers read partitions.", "text/markdown")},
    headers=headers,
)
```

### Flow 5: Search Providers

Request:

```http
GET /api/v1/providers/search?query=Kafka
Authorization: Bearer <token>
```

Route:

```python
def search_learning_providers(
    query: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ProviderSearchResponse]:
    return ProviderService().search_all(query)
```

Here `query` is a query parameter because:

- It is not in the path.
- It is a simple type.
- It has no default, so it is required.

## Part 19: Project Structure For A Real FastAPI App

MentorMind structure:

```text
app/
|-- main.py
|-- api/
|   `-- v1/
|       `-- router.py
|-- auth/
|   |-- dependencies.py
|   |-- schemas.py
|   `-- service.py
|-- core/
|   |-- config.py
|   `-- validation.py
|-- db/
|   |-- base.py
|   |-- models.py
|   `-- session.py
|-- topics/
|   |-- models.py
|   |-- schemas.py
|   `-- service.py
|-- rag/
|   |-- extraction.py
|   |-- models.py
|   |-- schemas.py
|   `-- service.py
|-- observability/
|   `-- middleware.py
`-- ...
```

### Why Split By Feature?

MentorMind mostly uses feature modules:

```text
topics/
lessons/
quizzes/
flashcards/
rag/
memory/
```

This is easier to grow than putting everything in:

```text
models.py
schemas.py
services.py
routes.py
```

for the whole app.

### Common Layer Meanings

| Layer | Purpose |
| --- | --- |
| `router.py` | HTTP route definitions. |
| `schemas.py` | Pydantic request and response models. |
| `models.py` | SQLAlchemy database models. |
| `service.py` | Business logic. |
| `dependencies.py` | FastAPI dependency functions. |
| `middleware.py` | Code wrapping requests and responses. |
| `config.py` | Settings and environment variables. |

### Good Rule

Routes should answer:

- What URL?
- What method?
- What input?
- What auth?
- What response?

Services should answer:

- What business action happens?
- What database writes happen?
- What external integrations are called?
- What domain rules apply?

## Part 20: FastAPI Features MentorMind Uses

MentorMind currently uses these FastAPI features:

| Feature | Where |
| --- | --- |
| `FastAPI()` app object | `app/main.py` |
| App factory | `create_app()` |
| `APIRouter` | `app/api/v1/router.py` |
| Path operation decorators | `@api_router.get`, `@api_router.post`, `@api_router.patch` |
| `response_model` | Most routes |
| `status_code` | `POST /topics` |
| Tags | All major route groups |
| Pydantic request bodies | Topic, auth, quiz, RAG, tutor routes |
| Path parameters | Topic IDs, node IDs, resource IDs |
| Query parameters | Provider search |
| `Depends` | Auth and database session |
| `Annotated` | Modern dependency declarations |
| `HTTPBearer` | Bearer-token auth |
| `HTTPException` | Service errors |
| `UploadFile` | RAG upload |
| `File()` | Multipart file parsing |
| `BackgroundTasks` | RAG upload jobs |
| Middleware | CORS, observability, rate limiting |
| `Request` and `Response` | Middleware |
| `TestClient` | Backend tests |
| Dependency overrides | Test database |
| OpenAPI docs | `/docs`, `/redoc`, `/openapi.json` |

## Part 21: FastAPI Features Not Used Here Yet

To master FastAPI, learn these too.

### Lifespan Events

Lifespan lets you run startup and shutdown logic.

Use cases:

- Open a shared model client.
- Warm caches.
- Connect to a message broker.
- Close resources on shutdown.

MentorMind does not currently need custom lifespan because setup is simple. Later, it could use lifespan for shared AI clients or worker resources.

### WebSockets

WebSockets allow two-way real-time communication.

Use cases:

- Live tutor chat streaming.
- Real-time background job progress.
- Collaborative study sessions.

MentorMind currently uses request/response HTTP. A future tutor chat could use WebSockets.

### Streaming Responses

FastAPI can stream responses with `StreamingResponse`.

Use cases:

- Token-by-token LLM output.
- Large file downloads.
- Server-sent event style output.

MentorMind currently waits for generation to finish, then returns JSON.

### Forms

FastAPI supports:

```python
from fastapi import Form
```

Use forms for traditional HTML form posts or OAuth2 password flows.

MentorMind's frontend sends JSON and multipart files, so it does not use `Form` directly.

### Cookies

FastAPI supports:

```python
from fastapi import Cookie
```

MentorMind stores bearer tokens in frontend local storage. A cookie-based auth version would need cookie handling and CSRF protection.

### Headers

FastAPI supports:

```python
from fastapi import Header
```

Useful for:

- API version headers.
- Request IDs.
- Feature flags.
- Custom client metadata.

MentorMind reads the `Authorization` header through `HTTPBearer`, not manual `Header`.

### Router-Level Dependencies

You can apply dependencies to an entire router.

Example:

```python
protected_router = APIRouter(dependencies=[Depends(get_current_user)])
```

MentorMind currently declares auth dependencies per route. That is explicit and beginner-friendly. Router-level dependencies reduce repetition in larger apps.

### `Security()` And OAuth2 Scopes

FastAPI has `Security()` for dependencies that include permission scopes.

Use cases:

- Admin-only endpoints.
- Paid-plan features.
- Organization roles.

MentorMind currently has user ownership checks, but not full role/scope authorization.

### Custom Exception Handlers

FastAPI lets you customize error responses globally.

Use cases:

- Consistent error envelope.
- Custom validation error format.
- Logging specific exceptions.

MentorMind uses default FastAPI error responses.

### Custom Response Classes

FastAPI can return:

- `JSONResponse`
- `PlainTextResponse`
- `HTMLResponse`
- `FileResponse`
- `StreamingResponse`
- custom response classes

MentorMind mostly returns normal JSON through response models. The rate limiter returns a simple `Response`.

### Mounted Sub-Applications

FastAPI can mount another ASGI app:

```python
app.mount("/static", StaticFiles(directory="static"), name="static")
```

MentorMind serves frontend separately, so it does not mount static files inside FastAPI.

### Custom OpenAPI

You can customize OpenAPI generation.

Use cases:

- Custom branding.
- Internal docs filtering.
- Adding special security schemes.

MentorMind uses default OpenAPI.

### Async SQLAlchemy

MentorMind uses synchronous SQLAlchemy sessions.

FastAPI can also work with async SQLAlchemy:

- `create_async_engine`
- `AsyncSession`
- `async_sessionmaker`

Async DB is useful at scale, but it adds complexity. Learn sync SQLAlchemy first.

### Server-Sent Events

SSE streams events over HTTP.

Use cases:

- Model generation progress.
- Job progress.
- Notification feeds.

MentorMind currently uses polling for jobs.

## Part 22: Common Beginner Mistakes

### Mistake 1: Confusing Path And Query Parameters

Route:

```python
@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    ...
```

Call:

```text
GET /items/123?q=hello
```

`item_id` comes from path. `q` comes from query string.

### Mistake 2: Forgetting `response_model`

Without response models, it is easier to accidentally leak fields or return inconsistent JSON.

Prefer:

```python
@api_router.get("/me", response_model=UserRead)
```

### Mistake 3: Putting All Logic In Routes

Bad:

```python
@app.post("/topics")
def create_topic(...):
    # 150 lines of validation, database writes, AI calls, and formatting
```

Better:

```python
@app.post("/topics", response_model=TopicRead)
def create_topic(...):
    return TopicService(db).create_topic(current_user, payload)
```

### Mistake 4: Manually Parsing JSON

Bad:

```python
body = await request.json()
title = body["title"]
```

Better:

```python
def create_topic(payload: TopicCreate):
    title = payload.title
```

Let Pydantic validate for you.

### Mistake 5: Returning Passwords Or Secrets

Always use response schemas that expose only safe fields.

### Mistake 6: Blocking The Event Loop

Do not put slow blocking work inside `async def` routes without thinking.

### Mistake 7: Forgetting Migrations

Changing SQLAlchemy models does not automatically update PostgreSQL. Use Alembic migrations.

### Mistake 8: Testing Against Production Dependencies

Use dependency overrides for tests:

```python
app.dependency_overrides[get_db] = override_get_db
```

### Mistake 9: Treating CORS As Backend Failure

If curl works but browser fails, check CORS.

### Mistake 10: Ignoring 422 Details

FastAPI validation errors tell you exactly what field failed and why. Read them carefully.

## Part 23: How To Add A New Endpoint To MentorMind

Use this checklist.

### Step 1: Decide The API Contract

Example feature:

```text
Mark a topic as archived.
```

Choose method and path:

```text
PATCH /api/v1/topics/{topic_id}/archive
```

Decide:

- Does it need auth? Yes.
- Does it need body? Maybe not.
- What response? `TopicRead`.

### Step 2: Add Or Reuse Schema

If no body is needed, no request schema required.

If body is needed:

```python
class TopicArchiveRequest(BaseModel):
    archived: bool
```

### Step 3: Add Service Method

In `app/topics/service.py`:

```python
def archive_topic(self, topic_id: UUID, user: User) -> Topic:
    topic = self.get_topic(topic_id, user)
    topic.status = "archived"
    self.db.commit()
    self.db.refresh(topic)
    return topic
```

### Step 4: Add Route

In `app/api/v1/router.py`:

```python
@api_router.patch("/topics/{topic_id}/archive", response_model=TopicRead, tags=["topics"])
def archive_topic(
    topic_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TopicRead:
    return TopicService(db).archive_topic(topic_id, current_user)
```

### Step 5: Add Test

In `tests/test_auth_topics.py`:

```python
def test_archive_topic(client: TestClient) -> None:
    access_token = login(client)
    headers = {"Authorization": f"Bearer {access_token}"}
    topic = client.post("/api/v1/topics", json={"title": "Kafka"}, headers=headers).json()

    response = client.patch(f"/api/v1/topics/{topic['id']}/archive", headers=headers)

    assert response.status_code == 200
    assert response.json()["status"] == "archived"
```

### Step 6: Check Docs

Open:

```text
http://127.0.0.1:8000/docs
```

Confirm the route appears under `topics`.

## Part 24: FastAPI Learning Exercises

Do these in order.

### Level 1: Tiny App

Create a separate file outside MentorMind:

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "hello"}
```

Run it. Open `/docs`.

### Level 2: Path Parameter

Add:

```python
@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"Hello {name}"}
```

Try:

```text
/hello/Ada
```

### Level 3: Query Parameter

Add:

```python
@app.get("/search")
def search(q: str, limit: int = 10):
    return {"q": q, "limit": limit}
```

Try:

```text
/search?q=kafka&limit=5
```

### Level 4: Request Body

Add:

```python
from pydantic import BaseModel, Field


class TodoCreate(BaseModel):
    title: str = Field(min_length=2)
    done: bool = False


@app.post("/todos")
def create_todo(payload: TodoCreate):
    return payload
```

Try valid and invalid JSON in `/docs`.

### Level 5: Dependency

Add:

```python
from typing import Annotated
from fastapi import Depends


def get_user() -> str:
    return "learner@example.com"


@app.get("/whoami")
def whoami(user: Annotated[str, Depends(get_user)]):
    return {"user": user}
```

Understand that the route did not call `get_user` manually. FastAPI did.

### Level 6: Error

Add:

```python
from fastapi import HTTPException, status


@app.get("/items/{item_id}")
def read_item(item_id: int):
    if item_id < 1:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return {"id": item_id}
```

### Level 7: Test

Write a test with `TestClient`.

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
```

### Level 8: MentorMind Practice

In MentorMind, add a small route:

```python
@api_router.get("/learning-tips", tags=["system"])
def learning_tips() -> list[str]:
    return ["Practice daily", "Review weak areas", "Test yourself"]
```

Then:

1. Open `/docs`.
2. Call the route.
3. Add a test.
4. Remove it when done if you do not want it in the app.

## Part 25: Production FastAPI Checklist

For a real production FastAPI backend:

### App And Server

- Run with Uvicorn or Gunicorn/Uvicorn workers depending on deployment.
- Put the app behind a reverse proxy or managed platform.
- Set proper host and port.
- Enable health checks.

### Secrets

- Use strong JWT secret.
- Never commit production `.env`.
- Rotate keys when needed.
- Keep email/API provider keys private.

### Database

- Use PostgreSQL for production.
- Run Alembic migrations.
- Enable backups.
- Monitor connection pool usage.
- Avoid long transactions.

### Security

- Restrict CORS origins.
- Validate auth on protected routes.
- Avoid leaking internal errors.
- Add authorization rules, not just authentication.
- Use HTTPS in production.

### Observability

- Log request IDs.
- Record latency.
- Track error rates.
- Track database failures.
- Track external API latency.

### Performance

- Avoid blocking async routes.
- Move long work to workers.
- Paginate large lists.
- Avoid returning huge responses.
- Add caching carefully.

### Testing

- Test auth-required routes.
- Test validation errors.
- Test database behavior.
- Test file uploads.
- Test background job status.
- Add browser E2E tests for critical flows.

MentorMind already includes many of these foundations, but production hardening is always an ongoing practice.

## Part 26: Mental Models To Remember

### FastAPI Route Mental Model

```text
Decorator says method and path.
Function signature says where inputs come from.
Dependencies prepare shared resources.
Pydantic validates body and serializes response.
Service layer does business work.
Return value becomes JSON.
```

### Dependency Mental Model

```text
I need X for this route.
Instead of creating X manually,
I declare X with Depends(...),
and FastAPI provides it.
```

### Pydantic Mental Model

```text
Python type hints become runtime validation.
Invalid data becomes 422.
Valid data becomes typed Python objects.
Response models become predictable JSON.
```

### MentorMind Backend Mental Model

```text
app/main.py
  -> builds FastAPI app
  -> adds middleware
  -> includes /api/v1 router

app/api/v1/router.py
  -> maps HTTP endpoints to service calls

dependencies
  -> provide database session and current user

schemas
  -> define API contracts

services
  -> implement business logic

models
  -> define database tables
```

## Part 27: What To Learn Next

If you want to master FastAPI, study in this order:

1. Python type hints.
2. HTTP methods and status codes.
3. Pydantic models.
4. Path and query parameters.
5. Request bodies.
6. Response models.
7. Dependencies.
8. Authentication.
9. SQLAlchemy sessions.
10. Alembic migrations.
11. Middleware.
12. Testing with dependency overrides.
13. File uploads.
14. Background tasks.
15. Lifespan events.
16. WebSockets and streaming.
17. Production deployment.

MentorMind gives you examples for most of these. For the features not used here, build small side projects so the ideas become concrete.

## Quick Glossary

| Term | Meaning |
| --- | --- |
| API | A set of URLs clients can call. |
| Endpoint | One API route, such as `GET /dashboard`. |
| Route | The mapping between URL/method and Python function. |
| Path operation | FastAPI's term for one route function. |
| Path parameter | Value embedded in URL path, like `{topic_id}`. |
| Query parameter | Value after `?`, like `?query=Kafka`. |
| Request body | JSON or form/file data sent by client. |
| Response body | Data returned by server. |
| Pydantic model | Typed validation/serialization class. |
| Dependency | Function FastAPI calls to provide a route parameter. |
| Middleware | Code that runs around every request/response. |
| ASGI | Python interface for async web apps. |
| Uvicorn | ASGI server used to run FastAPI. |
| OpenAPI | Standard schema describing an API. |
| Swagger UI | Interactive docs generated from OpenAPI. |
| ORM | Object-relational mapper, such as SQLAlchemy. |
| Migration | Versioned database schema change. |
| JWT | Signed token used for stateless-ish authentication. |
| Bearer token | Token sent in `Authorization: Bearer ...`. |
| CORS | Browser security rules for cross-origin requests. |

## Final Beginner Advice

FastAPI becomes much easier when you stop seeing it as magic.

Every route is just:

```text
HTTP request
  -> parse inputs
  -> validate data
  -> resolve dependencies
  -> call Python function
  -> serialize response
```

MentorMind is a strong learning project because it contains the real things backend engineers deal with:

- Auth.
- Database sessions.
- Pydantic schemas.
- Service layers.
- Middleware.
- File uploads.
- Background jobs.
- Tests.
- AI calls.
- Production settings.

Study one route at a time. Trace how the request enters, where each parameter comes from, which dependency runs, which service is called, and which schema shapes the response. Do that repeatedly, and FastAPI will become a tool you can reason with instead of a framework you are guessing at.
