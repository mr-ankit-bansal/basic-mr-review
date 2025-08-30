from pydantic import BaseModel
from typing import List


class ReviewComment(BaseModel):
    file_path: str     # Path of the file in the MR
    line: int          # Line number in the diff where issue is found
    comment: str       # The actual review comment text


class ReviewResponse(BaseModel):
    comments: List[ReviewComment]