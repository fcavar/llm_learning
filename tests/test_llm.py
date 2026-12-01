import io
import json

from application_agent.llm import ask_model


# Tests for ask_model
def test_ask_model_sends_prompt_and_returns_reply(monkeypatch):
    def fake_urlopen(request, timeout):
        assert request.full_url == "http://127.0.0.1:11434/api/chat"
        assert request.get_method() == "POST"
        assert request.get_header("Content-type") == "application/json"
        assert timeout == 120
        payload = json.loads(request.data.decode("utf-8"))
        assert payload == {
            "model": "qwen3:4b-instruct",
            "messages": [{"role": "user", "content": "Erkläre Python"}],
            "stream": False,
        }
        return io.BytesIO(json.dumps({"message": {"content": "Eine Sprache"}}).encode("utf-8"))

    monkeypatch.setattr("application_agent.llm.urlopen", fake_urlopen)

    assert ask_model("Erkläre Python") == "Eine Sprache"
