import unittest
from src.models import registry
from src.router import Router

class TestRouter(unittest.TestCase):
    def setUp(self):
        self.router = Router(registry)

    def test_simple_route(self):
        # Short prompt should route to local
        result = self.router.route("Hello")
        self.assertIn("Routing to llama-3-70b", result)

    def test_complex_route(self):
        # Prompt with "architecture" and "optimize" should route to paid
        result = self.router.route("Explain the architecture and optimize the security layer.")
        self.assertIn("Routing to gpt-4o", result)

if __name__ == "__main__":
    unittest.main()
