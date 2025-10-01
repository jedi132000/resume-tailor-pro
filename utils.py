import os

def get_openai_api_key():
    key = os.getenv('OPENAI_API_KEY')
    if not key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")
    return key

def get_serper_api_key():
    key = os.getenv('SERPAPI_API_KEY')
    if not key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")
    return key