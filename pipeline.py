from langgraph.graph import StateGraph, END
from models.schemas import PipelineState
from agents.ingestion import ingestion_agent
from agents.extraction import extraction_agent
from agents.validation import validation_agent
from agents.report import report_agent


def should_continue(state: PipelineState) -> str:
    """Stop the graph early if any agent set an error."""
    if state.error:
        return END
    return "continue"


def build_pipeline() -> StateGraph:
    graph = StateGraph(PipelineState)

    graph.add_node("ingestion", ingestion_agent)
    graph.add_node("extraction", extraction_agent)
    graph.add_node("validation", validation_agent)
    graph.add_node("report", report_agent)

    graph.set_entry_point("ingestion")

    graph.add_conditional_edges("ingestion", should_continue, {"continue": "extraction", END: END})
    graph.add_conditional_edges("extraction", should_continue, {"continue": "validation", END: END})
    graph.add_conditional_edges("validation", should_continue, {"continue": "report", END: END})
    graph.add_edge("report", END)

    return graph.compile()


pipeline = build_pipeline()
