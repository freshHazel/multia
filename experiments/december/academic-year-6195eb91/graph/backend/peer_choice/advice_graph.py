"""A one-round, private clarification between reading and appraisal."""
from functools import lru_cache
from typing import TypedDict
from langgraph.graph import END, START, StateGraph


class ReadDecision(TypedDict):
    clarify: bool
    next_event: str


@lru_cache(maxsize=1)
def read_graph():
    workflow = StateGraph(ReadDecision)
    workflow.add_node("direct", lambda _: {"next_event": "appraise"})
    workflow.add_node("ask", lambda _: {"next_event": "clarification_question"})
    workflow.add_conditional_edges(START, lambda state: "ask" if state["clarify"] else "direct",
                                   {"ask": "ask", "direct": "direct"})
    workflow.add_edge("direct", END)
    workflow.add_edge("ask", END)
    return workflow.compile()


def after_read(mode, source, submitted):
    clarify = (mode == "clarify" and not submitted and source["sender"]
               and source["course"] and source["course_topic"] and not source["is_question"])
    return read_graph().invoke({"clarify": bool(clarify)})["next_event"]


class AppraisalState(TypedDict):
    student: dict
    source: str
    response: dict
    evaluated: dict
    minute: int
    event: int


@lru_cache(maxsize=1)
def appraisal_graph():
    from . import appraisal_v2

    def write_claims(record):
        student = record['student']
        appraisal_v2.apply(student, record['source'], record['response'], record['evaluated'],
                           record['minute'], record['event'])
        return {'student': student}

    graph = StateGraph(AppraisalState)
    graph.add_node('apply_evidence', write_claims)
    graph.add_edge(START, 'apply_evidence')
    graph.add_edge('apply_evidence', END)
    return graph.compile()
