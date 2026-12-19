import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()


def _service_url(value, fallback):
    value = (value or '').strip().rstrip('/')
    return value if value.startswith(('http://', 'https://')) else fallback


backend_url = _service_url(os.getenv('backend_url'), 'http://localhost:3030')
sentiment_analyzer_url = _service_url(
    os.getenv('sentiment_analyzer_url'), 'http://localhost:5050'
)


def get_request(endpoint, **kwargs):
    """GET JSON from the Express backend; raise on HTTP/network failures."""
    timeout = kwargs.pop('timeout', 10)
    request_url = f"{backend_url}/{endpoint.lstrip('/')}"
    response = requests.get(request_url, timeout=timeout, **kwargs)
    response.raise_for_status()
    return response.json()


def analyze_review_sentiments(text):
    """Return the sentiment service's JSON result for a review."""
    request_url = f"{sentiment_analyzer_url}/analyze/{
        quote(
            str(text),
            safe='')}"
    response = requests.get(request_url, timeout=10)
    response.raise_for_status()
    return response.json()


def post_review(data_dict):
    """POST a review to the Express backend and return its JSON response."""
    request_url = f"{backend_url}/insert_review"
    response = requests.post(request_url, json=data_dict, timeout=10)
    response.raise_for_status()
    return response.json()
