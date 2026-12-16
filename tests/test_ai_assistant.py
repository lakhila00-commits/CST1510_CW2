from app_model.ai_assistant import RoadSafetyAssistant


class FakeCompletions:
    def create(self, **_):
        choice = type("Choice", (), {"message": type("Message", (), {"content": "Verified answer"})()})()
        return type("Response", (), {"choices": [choice]})()


class FakeClient:
    chat = type("Chat", (), {"completions": FakeCompletions()})()


def test_mocked_ai_response():
    ok, message = RoadSafetyAssistant(client=FakeClient()).answer("How many?", {"total_collisions": 2})
    assert ok and message == "Verified answer"


def test_missing_key_is_handled():
    ok, message = RoadSafetyAssistant(api_key=None).answer("How many?", {})
    assert not ok and "unavailable" in message


def test_service_error_is_handled():
    class BrokenClient:
        chat = type("Chat", (), {"completions": type("Completions", (), {"create": lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("down"))})()})()
    ok, message = RoadSafetyAssistant(client=BrokenClient()).answer("How many?", {})
    assert not ok and "could not be reached" in message
