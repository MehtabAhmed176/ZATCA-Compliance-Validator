from langgraph.graph import StateGraph, END
from models.schemas import PipelineState
from agents.ingestion import ingestion_agent
from agents.relevance_check import relevance_check_agent
from agents.extraction import extraction_agent
from agents.verification import verification_agent
from agents.validation import validation_agent
from agents.report import report_agent


def should_continue(state: PipelineState) -> str:
    if state.error:
        return END
    return "continue"


def build_pipeline() -> StateGraph:
    graph = StateGraph(PipelineState)

    graph.add_node("ingestion", ingestion_agent)
    graph.add_node("relevance_check", relevance_check_agent)
    graph.add_node("extraction", extraction_agent)
    graph.add_node("verification", verification_agent)
    graph.add_node("validation", validation_agent)
    graph.add_node("reporting", report_agent)

    graph.set_entry_point("ingestion")

    graph.add_conditional_edges("ingestion", should_continue, {"continue": "relevance_check", END: END})
    graph.add_conditional_edges("relevance_check", should_continue, {"continue": "extraction", END: END})
    graph.add_conditional_edges("extraction", should_continue, {"continue": "verification", END: END})
    graph.add_conditional_edges("verification", should_continue, {"continue": "validation", END: END})
    graph.add_conditional_edges("validation", should_continue, {"continue": "reporting", END: END})
    graph.add_edge("reporting", END)

    return graph.compile()


pipeline = build_pipeline()