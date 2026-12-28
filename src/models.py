from typing import Dict, Optional
import enum

class ModelType(enum.Enum):
    PAID = "paid"
    LOCAL = "local"

class ModelConfig:
    def __init__(self, name: str, model_type: ModelType, provider_url: str, cost_per_1k: float):
        self.name = name
        self.model_type = model_type
        self.provider_url = provider_url
        self.cost_per_1k = cost_per_1k

class ModelRegistry:
    def __init__(self):
        self._models: Dict[str, ModelConfig] = {}

    def add_model(self, config: ModelConfig):
        self._models[config.name] = config

    def get_model(self, name: str) -> Optional[ModelConfig]:
        return self._models.get(name)

    def get_all_models(self) -> Dict[str, ModelConfig]:
        return self._models

# Default configuration with example models
registry = ModelRegistry()
registry.add_model(ModelConfig("gpt-4o", ModelType.PAID, "https://api.openai.com/v1/chat/completions", 5.0))
registry.add_model(ModelConfig("claude-3.5", ModelType.PAID, "https://api.anthropic.com/v1/messages", 8.0))
registry.add_model(ModelConfig("qwen-max", ModelType.PAID, "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation", 2.5))
registry.add_model(ModelConfig("llama-3-70b", ModelType.LOCAL, "http://localhost:11434", 0.0))

if __name__ == "__main__":
    print(f"Registered models: {list(registry.get_all_models().keys())}")
