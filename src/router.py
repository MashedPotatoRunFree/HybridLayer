from typing import List, Dict, Protocol
from .models import ModelRegistry, ModelConfig, ModelType
from .scorers import HeuristicScorer, ModelScorer

class ScoringStrategy(Protocol):
    def score(self, prompt: str) -> Dict[str, float]:
        ...

class Router:
    def __init__(self, registry: ModelRegistry, scorer: ScoringStrategy = None, use_model_scorer: bool = True):
        self.registry = registry
        # Select scorer based on configuration
        if scorer is not None:
            self.scorer = scorer
        elif use_model_scorer:
            self.scorer = ModelScorer()
        else:
            self.scorer = HeuristicScorer()
            
        self.complexity_threshold = 20 

    def analyze_complexity(self, prompt: str) -> Dict[str, float]:
        """
        Analyzes the prompt using the configured scoring strategy.
        """
        scores = self.scorer.score(prompt)
        total_score = sum(scores.values())
        
        return {
            "scores": scores,
            "total": total_score
        }

    def route(self, prompt: str) -> str:
        analysis = self.analyze_complexity(prompt)
        total_score = analysis["total"]
        scores = analysis["scores"]
        
        print(f"--- Router Decision ---")
        print(f"Total Score: {total_score:.2f}")
        print(f"Breakdown: {scores}")
        
        models = self.registry.get_all_models()
        paid_models = [m for m in models.values() if m.model_type == ModelType.PAID]
        local_models = [m for m in models.values() if m.model_type == ModelType.LOCAL]

        if total_score > self.complexity_threshold and paid_models:
            selected = paid_models[0]
            print(f"Action: Routing to PAID model: {selected.name}")
            return f"Routing to {selected.name} at {selected.provider_url}"
        elif local_models:
            selected = local_models[0]
            print(f"Action: Routing to LOCAL model: {selected.name}")
            return f"Routing to {selected.name} at {selected.provider_url}"
        else:
            print("Action: No suitable model found.")
            return "No suitable model found."

if __name__ == "__main__":
    from .models import registry
    router = Router(registry)
    
    # Test cases
    print("Test 1 (Simple):")
    print(router.route("Hello, how are you?"))
    print("-" * 30)
    print("Test 2 (Complex - Coding):")
    print(router.route("Write a python function to sort a list of dictionaries by a key."))
    print("-" * 30)
    print("Test 3 (Complex - Architecture):")
    print(router.route("Explain the architecture of a distributed system and optimize the security layer."))
    print("-" * 30)
    print("Test 4 (Creative):")
    print(router.route("Write a poem about a robot learning to feel."))
