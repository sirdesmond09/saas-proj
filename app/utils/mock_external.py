import json
import os

DATA_PATH = os.path.join(
    os.path.dirname(__file__), "../../data/external_api_responses.json"
)


def load_mock_response(
    service: str, operation: str, response_type: str = "success_response"
):
    with open(DATA_PATH, "r") as f:
        data = json.load(f)
    key = f"{service}_api"
    if key not in data or operation not in data[key]:
        return None
    return data[key][operation].get(response_type)
