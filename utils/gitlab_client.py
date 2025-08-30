import gitlab
from gitlab.exceptions import GitlabCreateError
from config import GITLAB_URL, GITLAB_TOKEN, PROJECT_ID
import re

gl = gitlab.Gitlab(GITLAB_URL, private_token=GITLAB_TOKEN)
project = gl.projects.get(PROJECT_ID)

def get_mr_changes(mr_id: int):
    """Fetch MR changes (diffs)."""
    mr = project.mergerequests.get(mr_id)
    return mr.changes()

def find_diff_line(diff: str, line_number: int):
    """
    Parses a git diff and returns the correct old_line or new_line
    and its type (+, -, or context) based on the provided line_number.
    """
    old_line_count = 0
    new_line_count = 0
    
    # Split the diff into hunks
    hunks = re.split(r"(@@ -(\d+),\d+ \+(\d+),\d+ @@)", diff)
    
    for i in range(1, len(hunks), 4):
        hunk_header = hunks[i]
        hunk_content = hunks[i+3]
        
        match = re.match(r"@@ -(\d+),\d+ \+(\d+),\d+ @@", hunk_header)
        old_line_count = int(match.group(1)) - 1
        new_line_count = int(match.group(2)) - 1
        
        for line in hunk_content.splitlines():
            if line.startswith('+'):
                new_line_count += 1
                if new_line_count == line_number:
                    return {'new_line': new_line_count, 'type': 'new'}
            elif line.startswith('-'):
                old_line_count += 1
                if old_line_count == line_number:
                    return {'old_line': old_line_count, 'type': 'old'}
            elif line.startswith(' '):
                old_line_count += 1
                new_line_count += 1
                if new_line_count == line_number:
                    return {'old_line': old_line_count, 'new_line': new_line_count, 'type': 'context'}

    return None

def add_inline_comment(mr_id: int, file_path: str, line_number: int, comment: str, changes_data: dict):
    """Add inline comment to MR."""
    mr = project.mergerequests.get(mr_id)
    file_change = next((c for c in changes_data["changes"] if c["new_path"] == file_path), None)
    
    if not file_change:
        print(f"Skipping comment on {file_path}:{line_number}. File not found in diff.")
        return None

    line_info = find_diff_line(file_change["diff"], line_number)
    
    if not line_info:
        print(f"Skipping comment on {file_path}:{line_number}. Line not found in diff.")
        return None

    position = {
        "base_sha": mr.diff_refs["base_sha"],
        "start_sha": mr.diff_refs["start_sha"],
        "head_sha": mr.diff_refs["head_sha"],
        "position_type": "text",
    }
    
    # Use the 'type' field to correctly populate the position dictionary
    if line_info['type'] == 'new':
        position['new_path'] = file_path
        position['new_line'] = line_info['new_line']
        position['line_code'] = f"new_{mr.diff_refs['head_sha']}_{file_path}_{line_info['new_line']}"
    elif line_info['type'] == 'old':
        position['old_path'] = file_path
        position['old_line'] = line_info['old_line']
        position['line_code'] = f"old_{mr.diff_refs['head_sha']}_{file_path}_{line_info['old_line']}"
    elif line_info['type'] == 'context':
        position['new_path'] = file_path
        position['new_line'] = line_info['new_line']
        position['old_path'] = file_path
        position['old_line'] = line_info['old_line']
        position['line_code'] = f"{mr.diff_refs['head_sha']}_{file_path}_{line_info['old_line']}_{line_info['new_line']}"
    else:
        print(f"Skipping comment on {file_path}:{line_number}. Unknown line type.")
        return None

    try:
        discussions = mr.discussions.create({
            "body": comment,
            "position": position
        })
        return discussions
    except GitlabCreateError as e:
        print(f"Failed to add comment on {file_path}:{line_number} due to API error: {e}")
        print(f"Position data: {position}")
        return None