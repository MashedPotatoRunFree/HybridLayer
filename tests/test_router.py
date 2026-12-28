import unittest
from src.models import registry
from src.router import Router

class TestRouter(unittest.TestCase):
    def setUp(self):
        self.router = Router(registry)

    def test_simple_route(self):
        # Simple prompt should stay local
        result = self.router.route("Hello, how are you?")
        self.assertIn("Routing to llama-3-70b", result)

    def test_complex_coding_route(self):
        # Coding keywords should trigger paid model
        result = self.router.route("Write a python function to sort a list of dictionaries by a key.")
        self.assertIn("Routing to gpt-4o", result)

    def test_complex_architecture_route(self):
        # Architecture keywords should trigger paid model
        result = self.router.route("Explain the architecture of a distributed system and optimize the security layer.")
        self.assertIn("Routing to gpt-4o", result)

    def test_creative_route(self):
        # Creative keywords should trigger paid model
        result = self.router.route("Write a poem about a robot learning to feel.")
        self.assertIn("Routing to gpt-4o", result)

if __name__ == "__main__":
    unittest.main()
