from typing import TypedDict

from langgraph.graph import END, StateGraph


class LearningWorkflowState(TypedDict, total=False):
    topic: str
    learner_context: str
    mode: str
    lesson: str
    quiz: str
    flashcards: str
    plan: str
    progress: str
    tool_context: str


def teacher_agent(state: LearningWorkflowState) -> LearningWorkflowState:
    topic = state["topic"]
    return {**state, "lesson": f"Teach {topic} using a mental model, worked example, and visual diagram."}


def resource_tool_node(state: LearningWorkflowState) -> LearningWorkflowState:
    topic = state["topic"]
    return {**state, "tool_context": f"Retrieved resource context and learner notes for {topic}."}


def quiz_agent(state: LearningWorkflowState) -> LearningWorkflowState:
    topic = state["topic"]
    return {**state, "quiz": f"Assess {topic} with multiple-choice, true/false, and short-answer questions."}


def flashcard_agent(state: LearningWorkflowState) -> LearningWorkflowState:
    topic = state["topic"]
    return {**state, "flashcards": f"Create spaced-review-ready flashcards for {topic}."}


def planner_agent(state: LearningWorkflowState) -> LearningWorkflowState:
    topic = state["topic"]
    return {**state, "plan": f"Plan the next study session for {topic} based on current gaps."}


def progress_agent(state: LearningWorkflowState) -> LearningWorkflowState:
    context = state.get("learner_context", "No prior context")
    return {**state, "progress": f"Analyze learner progress using context: {context}"}


def route_after_teacher(state: LearningWorkflowState) -> str:
    mode = state.get("mode", "full")
    if mode == "lesson_only":
        return "progress"
    if mode == "assessment":
        return "quiz"
    return "resource_tool"


def route_after_resource_tool(state: LearningWorkflowState) -> str:
    mode = state.get("mode", "full")
    if mode == "plan_only":
        return "planner"
    return "quiz"


def build_learning_graph():
    graph = StateGraph(LearningWorkflowState)
    graph.add_node("teacher", teacher_agent)
    graph.add_node("resource_tool", resource_tool_node)
    graph.add_node("quiz", quiz_agent)
    graph.add_node("flashcards", flashcard_agent)
    graph.add_node("planner", planner_agent)
    graph.add_node("progress", progress_agent)
    graph.set_entry_point("teacher")
    graph.add_conditional_edges("teacher", route_after_teacher, {"resource_tool": "resource_tool", "quiz": "quiz", "progress": "progress"})
    graph.add_conditional_edges("resource_tool", route_after_resource_tool, {"quiz": "quiz", "planner": "planner"})
    graph.add_edge("quiz", "flashcards")
    graph.add_edge("flashcards", "planner")
    graph.add_edge("planner", "progress")
    graph.add_edge("progress", END)
    return graph.compile()
