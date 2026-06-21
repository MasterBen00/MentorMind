from pydantic import BaseModel


class LearningWorkflowRequest(BaseModel):
    topic: str
    learner_context: str = "New learner"
    mode: str = "full"


class LearningWorkflowResponse(BaseModel):
    run_id: str | None = None
    topic: str
    lesson: str = ""
    quiz: str = ""
    flashcards: str = ""
    plan: str = ""
    progress: str = ""
    tool_context: str = ""


class AICompletionRequest(BaseModel):
    system: str = "You are MentorMind, a precise learning coach."
    prompt: str


class AICompletionResponse(BaseModel):
    response: str
