from typing import Any, TypedDict


from langgraph.graph import StateGraph, START, END

from rag_pgvector import search_schemes
from eligibility import check_eligibility
from application_agent import application_agent
from llm import extract_user_profile


class SchemeAssistantState(TypedDict, total=False):
    user_query: str
    user_profile: dict[str, Any]
    top_k: int
    recommendations: list[dict[str, Any]]


def discovery_node(state: SchemeAssistantState):
    """Retrieve relevant government schemes using pgvector."""
    results = search_schemes(
        state["user_query"],
        top_k=state.get("top_k", 3)
    )

    return {"recommendations": results}


def eligibility_node(state: SchemeAssistantState):
    """Check eligibility using the existing rule-based agent."""
    profile = state.get("user_profile") or {}
    updated = []

    for item in state.get("recommendations", []):
        scheme = item["scheme"]

        eligibility_result = check_eligibility(scheme, profile)

        updated.append({
            **item,
            "eligibility": eligibility_result
        })

    return {"recommendations": updated}


def application_node(state: SchemeAssistantState):
    """Generate application guidance using the existing agent."""
    updated = []

    for item in state.get("recommendations", []):
        scheme = item["scheme"]

        application_result = application_agent(scheme)

        updated.append({
            **item,
            "application": application_result
        })

    return {"recommendations": updated}


# Build the LangGraph workflow.
workflow = StateGraph(SchemeAssistantState)

workflow.add_node("discovery", discovery_node)
workflow.add_node("eligibility", eligibility_node)
workflow.add_node("application", application_node)

workflow.add_edge(START, "discovery")
workflow.add_edge("discovery", "eligibility")
workflow.add_edge("eligibility", "application")
workflow.add_edge("application", END)

scheme_assistant_graph = workflow.compile()


def run_workflow(
    user_query: str,
    user_profile: dict[str, Any] | None = None,
    top_k: int = 3
):
    """Extract the profile when needed and run the complete workflow."""

    if user_profile is None:
        user_profile = extract_user_profile(user_query)

    result = scheme_assistant_graph.invoke({
    "user_query": user_query,
    "user_profile": user_profile,
    "top_k": top_k
    })
    
    return {**result, "user_profile": user_profile}

if __name__ == "__main__":
    query = (
        "I am a 20-year-old college student from Karnataka "
        "with a yearly family income of 2 lakh. "
        "Find government scholarships for me."
    )

    result = run_workflow(query)

    print("\nExtracted profile:")
    print(result.get("user_profile"))

    for item in result.get("recommendations", []):
        scheme = item["scheme"]

        print("\n" + "=" * 50)
        print("Scheme:", scheme.get("scheme_name", "Unknown"))
        print("Similarity score:", round(item.get("score", 0.0), 4))
        print("Eligibility:", item.get("eligibility"))
        print("Application guidance:", item.get("application"))
