from typing import List
from .models import ModelRegistry, ModelConfig, ModelType

class Router:
    def __init__(self, registry: ModelRegistry):
        self.registry = registry
        # Simple heuristic for complexity
        # Higher length/complexity words -> Paid
        # Short, repetitive, or simple queries -> Local
        self.complexity_threshold = 100 

    def analyze_complexity(self, prompt: str) -> float:
        # Simple heuristic: length + count of specialized words
        score = len(prompt)
        specialized_words = ["architecture", "implement", "refactor", "optimize", "security"]
        for word in specialized_words:
            if word in prompt.lower():
                score += 20
        return score

    def route(self, prompt: str) -> str:
        score = self.analyze_complexity(prompt)
        print(f"Prompt Complexity Score: {score}")
        
        # Logic: If score is high, use the first PAID model. 
        # Otherwise, use the first LOCAL model.
        models = self.registry.get_all_models()
        paid_models = [m for m in models.values() if m.model_type == ModelType.PAID]
        local_models = [m for m in models.values() if m.model_type == ModelType.LOCAL]

        if score > self.complexity_threshold and paid_models:
            selected = paid_models[0]
            print(f"Routing to PAID model: {selected.name}")
            return f"Routing to {selected.name} at {selected.provider_url}"
        elif local_models:
            selected = local_models[0]
            print(f"Routing to LOCAL model: {selected.name}")
            return f"Routing to {selected.name} at {selected.provider_url}"
        else:
            return "No suitable model found."

if __name__ == "__main__":
    # Test cases
    from .models import registry
    router = Router(registry)
    
    print("Test 1 (Simple):")
    print(router.route("Hello, how are you?"))
    print("-" * 20)
    print("Test 2 (Complex):")
    print(router.route("Explain the architecture of a distributed system and optimize the security layer."))
