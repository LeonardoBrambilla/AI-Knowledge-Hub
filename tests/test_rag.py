import pytest
from app.rag.retriever import AzureRAGChain
from app.agents.graph import AzureAgentGraph

@pytest.fixture
def rag_chain():
    return AzureRAGChain()

@pytest.fixture
def agent_graph():
    return AzureAgentGraph()

def test_rag_query(rag_chain):
    """Teste de query RAG"""
    response = rag_chain.query("Teste de pergunta")
    assert isinstance(response, str)
    assert len(response) > 0

def test_agent_graph(agent_graph):
    """Teste do agent graph"""
    from langchain_core.messages import HumanMessage
    
    initial_state = {
        "question": "Qual é a data de hoje?",
        "context": "",
        "response": "",
        "confidence": 0.0,
        "messages": [HumanMessage(content="Teste")],
        "intermediate_steps": []
    }
    
    compiled_graph = agent_graph.create_graph()
    result = compiled_graph.invoke(initial_state)
    
    assert "response" in result
    assert result["confidence"] >= 0.0
    assert result["confidence"] <= 1.0