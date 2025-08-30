from models import ReviewResponse, ReviewComment
import json

def parse_review_response(response) -> ReviewResponse:
    if isinstance(response, ReviewResponse):
        return response
    elif isinstance(response, dict):
        return ReviewResponse(**response)
    elif isinstance(response, str):
        try:
            # Assume the string is a JSON payload
            parsed_data = json.loads(response)
            # The JSON should have a 'comments' key containing a list of comments
            # Each comment dictionary needs to be passed to ReviewComment
            comments = [ReviewComment(**c) for c in parsed_data.get("comments", [])]
            return ReviewResponse(comments=comments)
        except json.JSONDecodeError:
            # Handle cases where the LLM does not return valid JSON
            raise ValueError("LLM response is not a valid JSON string.")
    else:
        raise TypeError(f"Unexpected response type: {type(response)}")