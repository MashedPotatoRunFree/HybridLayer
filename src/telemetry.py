import time
import json
from typing import Dict, Any
from datetime import datetime
from .models import ModelConfig

class Telemetry:
    def __init__(self, log_file: str = "logs/telemetry.jsonl"):
        self.log_file = log_file
        # Ensure log directory exists
        import os
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    def log_request(self, prompt: str, model_config: ModelConfig, latency: float, status: str):
        """
        Logs the metadata for each routing decision.
        """
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "prompt_preview": prompt[:100],
            "model": model_config.name,
            "model_type": model_config.model_type.value,
            "cost": model_config.cost_per_1k,
            "latency_ms": latency * 1000,
            "status": status
        }
        
        with open(self.log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

# Global instance
telemetry = Telemetry()
