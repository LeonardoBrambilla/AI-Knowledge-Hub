from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from typing import TypedDict, Annotated, Any
from app.rag.retriever import AzureRAGChain
from app.evaluation.ragas import RAGASEvaluator
import logging
import operator

logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    question: str
    context: str
    response: str
    confidence: float
    messages: Annotated[list[BaseMessage], operator.add]
    intermediate_steps: list[dict]

class AzureAgentGraph:
    def __init__(self):
        self.rag = AzureRAGChain()
        self.evaluator = RAGASEvaluator()
    
    def planner_node(self, state: AgentState) -> AgentState:
        """Nó Planner: analisa e planeja"""
        logger.info(f"Planner: Analisando pergunta - {state['question'][:50]}...")
        
        state["messages"].append(
            AIMessage(content="Entendido. Vou consultar os documentos internos.")
        )
        
        state["intermediate_steps"].append({
            "step": "planner",
            "action": "analyze_question",
            "status": "completed"
        })
        
        return state
    
    def retriever_node(self, state: AgentState) -> AgentState:
        """Nó Retriever: recupera documentos"""
        logger.info("Retriever: Buscando documentos relevantes...")
        
        query_embedding = self.rag.embeddings.embed_query(state["question"])
        docs = self.rag.vector_store.hybrid_search(
            query=state["question"],
            query_vector=query_embedding,
            top_k=5
        )
        
        context = self.rag._format_docs(docs)
        state["context"] = context
        
        state["messages"].append(
            AIMessage(content=f"Encontrei {len(docs)} documentos relevantes.")
        )
        
        state["intermediate_steps"].append({
            "step": "retriever",
            "action": "search_documents",
            "documents_found": len(docs),
            "status": "completed"
        })
        
        return state
    
    def answer_node(self, state: AgentState) -> AgentState:
        """Nó Answer: gera resposta"""
        logger.info("Answer: Gerando resposta...")
        
        response = self.rag.query(state["question"])
        state["response"] = response
        
        state["messages"].append(
            AIMessage(content=response)
        )
        
        state["intermediate_steps"].append({
            "step": "answer",
            "action": "generate_response",
            "status": "completed"
        })
        
        return state
    
    def critic_node(self, state: AgentState) -> AgentState:
        """Nó Critic: avalia qualidade da resposta"""
        logger.info("Critic: Avaliando resposta...")
        
        # Usar RAGAS para avaliar
        evaluation = self.evaluator.evaluate(
            question=state["question"],
            answer=state["response"],
            context=state["context"]
        )
        
        state["confidence"] = evaluation["faithfulness"]
        
        if evaluation["faithfulness"] < 0.5:
            state["messages"].append(
                AIMessage(content="⚠️ Confiança baixa na resposta. Tente reformular a pergunta.")
            )
        
        state["intermediate_steps"].append({
            "step": "critic",
            "action": "evaluate_response",
            "evaluation": evaluation,
            "status": "completed"
        })
        
        return state
    
    def create_graph(self):
        """Criar e compilar graph"""
        graph = StateGraph(AgentState)
        
        # Adicionar nós
        graph.add_node("planner", self.planner_node)
        graph.add_node("retriever", self.retriever_node)
        graph.add_node("answer", self.answer_node)
        graph.add_node("critic", self.critic_node)
        
        # Conectar nós
        graph.add_edge(START, "planner")
        graph.add_edge("planner", "retriever")
        graph.add_edge("retriever", "answer")
        graph.add_edge("answer", "critic")
        graph.add_edge("critic", END)
        
        return graph.compile()

# Uso
if __name__ == "__main__":
    agent_graph = AzureAgentGraph()
    compiled_graph = agent_graph.create_graph()
    
    initial_state = {
        "question": "Qual a política de férias?",
        "context": "",
        "response": "",
        "confidence": 0.0,
        "messages": [HumanMessage(content="Qual a política de férias?")],
        "intermediate_steps": []
    }
    
    result = compiled_graph.invoke(initial_state)
    print(f"Resposta: {result['response']}")
    print(f"Confiança: {result['confidence']:.2%}")