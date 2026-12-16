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
