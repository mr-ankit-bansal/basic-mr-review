import sys
from utils.gitlab_client import get_mr_changes, add_inline_comment
from utils.groq_client import review_code
from utils.review_parser import parse_review_response

def main(mr_id: int):
    # 1. Fetch MR changes
    changes = get_mr_changes(mr_id)
    diffs = []
    for change in changes["changes"]:
        file_path = change["new_path"]
        diff_text = change["diff"]
        print(f"   ➡️ Found changes in file: {file_path}")
        diffs.append(f"File: {file_path}\n{diff_text}")

    # 2. Send to Groq LLM
    diff_str = "\n\n".join(diffs)
    review_response = review_code(diff_str)

    # 3. Parse results
    review_comments = parse_review_response(review_response)

    # 4. Post comments to GitLab MR
    for comment in review_comments.comments:
        file_path = comment.file_path
        line_number = comment.line
        text = comment.comment
        print(f"   ➡️ Commenting on {file_path}:{line_number} -> {text}")
        
        # Pass the 'changes' data as the last argument
        added_comment = add_inline_comment(mr_id, file_path, line_number, text, changes)
        if added_comment:
            print(f"✅ Added comment on {file_path}:{line_number}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <MR_ID>")
        sys.exit(1)
    mr_id = int(sys.argv[1])
    main(mr_id)