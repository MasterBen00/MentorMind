import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.ai.models import AgentRun
from app.auth.dependencies import get_current_user
from app.ai.schemas import AICompletionRequest, AICompletionResponse, LearningWorkflowRequest, LearningWorkflowResponse
from app.ai.service import AICompletionService
from app.ai.workflows import build_learning_graph
from app.auth.schemas import AuthSession, MagicLinkRequest, MagicLinkRequested, MagicLinkVerify
from app.auth.service import AuthService
from app.core.validation import IntegrationValidationService
from app.db.session import SessionLocal, get_db
from app.flashcards.schemas import FlashcardGenerateRequest, FlashcardRead, FlashcardReviewRequest
from app.flashcards.service import FlashcardService
from app.jobs.models import BackgroundJob
from app.jobs.schemas import JobRead
from app.jobs.service import JobService
from app.lessons.schemas import LessonCreateRequest, LessonRead
from app.lessons.service import LessonService
from app.memory.schemas import MemorySummary
from app.memory.service import MemoryService
from app.observability.middleware import metrics
from app.providers.schemas import ProviderSearchResponse
from app.providers.service import ProviderService
from app.quizzes.schemas import QuizAttemptRead, QuizRead, QuizSubmitRequest
from app.quizzes.service import QuizService
from app.rag.schemas import DocumentIngestRequest, DocumentRead, RagSearchRequest, RagSearchResult
from app.rag.extraction import DocumentExtractionService
from app.rag.service import RagService
from app.resources.schemas import ResourceRead, ResourceStatusUpdate
from app.resources.service import ResourceService
from app.study_plans.schemas import StudyPlanCreate, StudyPlanRead
from app.study_plans.service import StudyPlanService
from app.topics.schemas import DashboardSummary, KnowledgeNodeRead, KnowledgeNodeUpdate, TopicCreate, TopicRead
from app.topics.service import TopicService
from app.tutor.schemas import TutorChatRequest, TutorChatResponse
from app.tutor.service import TutorService
from app.users.models import User
from app.users.schemas import UserRead

api_router = APIRouter()
learning_graph = build_learning_graph()


@api_router.post("/auth/magic-link", response_model=MagicLinkRequested, tags=["auth"])
async def request_magic_link(payload: MagicLinkRequest, db: Annotated[Session, Depends(get_db)]) -> MagicLinkRequested:
    dev_link = await AuthService(db).request_magic_link(str(payload.email))
    return MagicLinkRequested(message="Magic link requested", dev_magic_link=dev_link)


@api_router.post("/auth/verify", response_model=AuthSession, tags=["auth"])
def verify_magic_link(payload: MagicLinkVerify, db: Annotated[Session, Depends(get_db)]) -> AuthSession:
    user, access_token = AuthService(db).verify_magic_link(payload.token)
    return AuthSession(access_token=access_token, user=user)


@api_router.get("/me", response_model=UserRead, tags=["users"])
def read_me(current_user: Annotated[User, Depends(get_current_user)]) -> UserRead:
    return current_user


@api_router.post("/topics", response_model=TopicRead, status_code=status.HTTP_201_CREATED, tags=["topics"])
def create_topic(
    payload: TopicCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TopicRead:
    return TopicService(db).create_topic(current_user, payload)


@api_router.get("/topics", response_model=list[TopicRead], tags=["topics"])
def list_topics(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[TopicRead]:
    return TopicService(db).list_topics(current_user)


@api_router.get("/topics/{topic_id}", response_model=TopicRead, tags=["topics"])
def get_topic(
    topic_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TopicRead:
    return TopicService(db).get_topic(topic_id, current_user)


@api_router.get("/dashboard", response_model=DashboardSummary, tags=["dashboard"])
def dashboard(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DashboardSummary:
    return TopicService(db).dashboard(current_user)


@api_router.get("/metrics", tags=["system"])
def read_metrics() -> dict[str, float | int]:
    return metrics.snapshot()


@api_router.get("/integrations/validate", tags=["system"])
async def validate_integrations(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    return await IntegrationValidationService(db).validate()


@api_router.get("/providers/search", response_model=list[ProviderSearchResponse], tags=["providers"])
def search_learning_providers(
    query: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ProviderSearchResponse]:
    return ProviderService().search_all(query)


@api_router.get("/jobs/{job_id}", response_model=JobRead, tags=["jobs"])
def get_job(
    job_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> JobRead:
    return JobService(db).get_for_user(current_user, job_id)


@api_router.patch("/topics/{topic_id}/nodes/{node_id}", response_model=KnowledgeNodeRead, tags=["topics"])
def update_knowledge_node(
    topic_id: UUID,
    node_id: UUID,
    payload: KnowledgeNodeUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> KnowledgeNodeRead:
    return TopicService(db).update_node(topic_id, node_id, current_user, payload.status, payload.mastery_level)


@api_router.post("/topics/{topic_id}/lessons/generate", response_model=LessonRead, tags=["lessons"])
async def generate_lesson(
    topic_id: UUID,
    payload: LessonCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> LessonRead:
    return await LessonService(db).generate(current_user, topic_id, payload.concept, payload.visual_mode)


@api_router.get("/topics/{topic_id}/resources", response_model=list[ResourceRead], tags=["resources"])
def recommend_resources(
    topic_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ResourceRead]:
    return ResourceService(db).recommendations(current_user, topic_id)


@api_router.patch("/resources/{resource_id}", response_model=ResourceRead, tags=["resources"])
def update_resource_status(
    resource_id: UUID,
    payload: ResourceStatusUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ResourceRead:
    return ResourceService(db).update_status(current_user, resource_id, payload.status)


@api_router.get("/topics/{topic_id}/quizzes/generate", response_model=QuizRead, tags=["quizzes"])
async def generate_quiz(
    topic_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> QuizRead:
    return await QuizService(db).generate(current_user, topic_id)


@api_router.post("/topics/{topic_id}/quizzes/attempts", response_model=QuizAttemptRead, tags=["quizzes"])
async def submit_quiz(
    topic_id: UUID,
    payload: QuizSubmitRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> QuizAttemptRead:
    return await QuizService(db).submit(current_user, topic_id, payload.answers)


@api_router.post("/topics/{topic_id}/flashcards/generate", response_model=list[FlashcardRead], tags=["flashcards"])
async def generate_flashcards(
    topic_id: UUID,
    payload: FlashcardGenerateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[FlashcardRead]:
    return await FlashcardService(db).generate(current_user, topic_id, payload.count)


@api_router.patch("/flashcards/{card_id}/review", response_model=FlashcardRead, tags=["flashcards"])
def review_flashcard(
    card_id: UUID,
    payload: FlashcardReviewRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> FlashcardRead:
    return FlashcardService(db).review(current_user, card_id, payload.remembered)


@api_router.post("/topics/{topic_id}/study-plans", response_model=StudyPlanRead, tags=["study plans"])
async def create_study_plan(
    topic_id: UUID,
    payload: StudyPlanCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> StudyPlanRead:
    return await StudyPlanService(db).create(current_user, topic_id, payload.duration_days)


@api_router.post("/rag/documents", response_model=DocumentRead, tags=["rag"])
async def ingest_document(
    payload: DocumentIngestRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DocumentRead:
    return await RagService(db).ingest_text(current_user, payload.filename, payload.content_type, payload.text)


@api_router.post("/rag/upload", response_model=DocumentRead, tags=["rag"])
async def upload_document(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
) -> DocumentRead:
    data = await file.read()
    text_content = DocumentExtractionService().extract(file.filename or "upload.txt", file.content_type or "text/plain", data)
    return await RagService(db).ingest_text(
        current_user,
        file.filename or "upload.txt",
        file.content_type or "application/octet-stream",
        text_content,
    )


def _process_upload_job(job_id: UUID, user_id: UUID, filename: str, content_type: str, data: bytes) -> None:
    import anyio

    db = SessionLocal()
    try:
        job = db.get(BackgroundJob, job_id)
        user = db.get(User, user_id)
        if job is None or user is None:
            return
        text_content = DocumentExtractionService().extract(filename, content_type, data)
        document = anyio.run(RagService(db).ingest_text, user, filename, content_type, text_content)
        JobService(db).complete(job, document.model_dump(mode="json"))
    except Exception as exc:
        job = db.get(BackgroundJob, job_id)
        if job is not None:
            JobService(db).fail(job, str(exc))
    finally:
        db.close()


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


@api_router.post("/rag/search", response_model=list[RagSearchResult], tags=["rag"])
async def search_documents(
    payload: RagSearchRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[RagSearchResult]:
    return await RagService(db).search(current_user, payload.query)


@api_router.post("/tutor/chat", response_model=TutorChatResponse, tags=["tutor"])
def tutor_chat(
    payload: TutorChatRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TutorChatResponse:
    topic = TopicService(db).get_topic(payload.topic_id, current_user)
    return TutorService(db).chat(current_user, topic, payload.message, payload.visual_mode)


@api_router.get("/memory/summary", response_model=MemorySummary, tags=["memory"])
async def memory_summary(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> MemorySummary:
    return await MemoryService(db).summarize(current_user)


@api_router.post("/ai/learning-workflow", response_model=LearningWorkflowResponse, tags=["ai"])
def run_learning_workflow(
    payload: LearningWorkflowRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> LearningWorkflowResponse:
    graph_input = {"topic": payload.topic, "learner_context": payload.learner_context, "mode": payload.mode}
    result = learning_graph.invoke(graph_input)
    run = AgentRun(
        user_id=current_user.id,
        workflow_name="learning_workflow",
        mode=payload.mode,
        input_json=json.dumps(graph_input),
        output_json=json.dumps(result),
    )
    db.add(run)
    db.commit()
    response = LearningWorkflowResponse(**result)
    response.run_id = str(run.id)
    return response


@api_router.post("/ai/complete", response_model=AICompletionResponse, tags=["ai"])
async def complete_with_ai(
    payload: AICompletionRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> AICompletionResponse:
    response = await AICompletionService().complete(payload.system, payload.prompt)
    return AICompletionResponse(response=response)
