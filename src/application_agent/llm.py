import json

from urllib.request import Request, urlopen


def ask_model(prompt: str) -> str:
    """Send a prompt to the local Ollama model and return its reply."""
    # Create the payload for the request to the Ollama API
    payload = {
        "model": "qwen3:4b-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }

    # Convert the payload to JSON and encode it as bytes
    json_data = json.dumps(payload).encode("utf-8")

    # Create a request to the local Ollama API endpoint with the appropriate headers
    request = Request(
        url="http://127.0.0.1:11434/api/chat",
        data=json_data,
        headers={"Content-Type": "application/json"},
    )

    # Send the request to the Ollama API and read the response
    with urlopen(request, timeout=120) as response:
        response_data = json.load(response)

    return response_data["message"]["content"]
