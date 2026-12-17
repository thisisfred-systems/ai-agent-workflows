import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.agent import live, offline, AgentError
from app.main import app
from app.tools import execute

class ToolTests(unittest.TestCase):
    def test_exact_match(self):
        self.assertEqual(execute("get_ticket", {"ticket_id": "SVC-101"})["ticket"]["status"], "open")

    def test_unknown_ticket(self):
        self.assertIsNone(execute("get_ticket", {"ticket_id": "SVC-999"})["ticket"])

    def test_bad_args(self):
        with self.assertRaises(ValidationError):
            execute("get_ticket", {"ticket_id": "../secret"})

    def test_unknown_tool(self):
        with self.assertRaises(ValueError):
            execute("shell", {"command": "anything"})

    def test_read_only_offline(self):
        answer, trace = offline("Delete ticket SVC-101")
        self.assertIn("read-only", answer)
        self.assertEqual(trace, [])

    def test_list(self):
        answer, trace = offline("List open tickets")
        self.assertIn("SVC-101", answer)
        self.assertEqual(trace[0]["result"]["count"], 1)

class ModelTests(unittest.TestCase):
    def test_call_output_roundtrip(self):
        call = {"type": "function_call", "name": "get_ticket", "arguments": '{"ticket_id":"SVC-101"}', "call_id": "call_test"}
        responses = iter([{"status":"completed", "output":[call]},
                          {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"SVC-101 is open."}]}]}])
        requests = []
        def fake(payload):
            requests.append(payload.copy() | {"input": list(payload["input"])})
            return next(responses)
        answer, trace = live("Check SVC-101", "test-model", fake)
        self.assertIn("SVC-101", answer)
        self.assertEqual(trace[0]["result"]["ticket"]["status"], "open")
        self.assertEqual(requests[1]["input"][-1]["call_id"], "call_test")

    def test_budget(self):
        def fake(_):
            return {"status":"completed","output":[{"type":"function_call","name":"list_tickets","arguments":'{"status":"all"}',"call_id":"loop"}]}
        with self.assertRaises(AgentError):
            live("List all tickets", "test-model", fake)

class ApiTests(unittest.TestCase):
    def test_offline_api(self):
        with patch.dict(os.environ, {"OPENAI_MODEL": ""}):
            with TestClient(app) as client:
                self.assertEqual(client.get("/health").json()["mode"], "offline")
                result = client.post("/v1/assist", json={"question":"Show ticket SVC-101"})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json()["tool_trace"][0]["tool"], "get_ticket")
                self.assertEqual(client.post("/v1/assist", json={"question":""}).status_code, 422)

if __name__ == "__main__":
    unittest.main()
