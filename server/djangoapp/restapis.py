import os

import requests
from dotenv import load_dotenv

load_dotenv()

backend_url = os.getenv('backend_url', 'http://localhost:3030').strip().rstrip('/')
if not backend_url.startswith(('http://', 'https://')):
    backend_url = 'http://localhost:3030'
sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url',
    default="http://localhost:5050/")


def get_request(endpoint, **kwargs):
    """Send a GET request to the Express backend and return its JSON payload."""
    request_url = f"{backend_url}/{endpoint.lstrip('/')}"
    response = requests.get(request_url, timeout=kwargs.pop('timeout', 10), **kwargs)
    response.raise_for_status()
    return response.json()


# Sentiment and review proxy helpers are intentionally left for their later lab steps.
