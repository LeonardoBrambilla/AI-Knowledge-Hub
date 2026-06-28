from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)
from datasets import Dataset
import logging

logger = logging.getLogger(__name__)

class RAGASEvaluator:
    def __init__(self):
        self.metrics = [
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall
        ]
    
    def evaluate(self, question: str, answer: str, context: str) -> dict:
        """Avaliar resposta com RAGAS"""
        
        try:
            # Criar dataset
            dataset = Dataset.from_dict({
                "question": [question],
                "answer": [answer],
                "contexts": [[context]],
                "ground_truth": [""]  # Opcional
            })
            
            # Avaliar
            result = evaluate(dataset, metrics=self.metrics)
            
            evaluation = {
                "faithfulness": result["faithfulness"][0],
                "answer_relevancy": result["answer_relevancy"][0],
                "context_precision": result["context_precision"][0],
                "context_recall": result["context_recall"][0],
            }
            
            logger.info(f"Avaliação: {evaluation}")
            return evaluation
        
        except Exception as e:
            logger.error(f"Erro ao avaliar: {str(e)}")
            return {
                "faithfulness": 0.0,
                "answer_relevancy": 0.0,
                "context_precision": 0.0,
                "context_recall": 0.0,
            }