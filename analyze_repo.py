import requests
import base64

def analyze_repo(owner, repo, github_token=None):
    headers = {'Authorization': f'token {github_token}'} if github_token else {}
    tree_url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1'
    try:
        tree_res = requests.get(tree_url, headers=headers)
        tree_res.raise_for_status()
        files = [item for item in tree_res.json().get('tree', []) if item.get('type') == 'blob']
    except Exception as e:
        print(f"Error fetching tree for {owner}/{repo}: {e}")
        return {'totalFiles': 0, 'totalLines': 0}
    total_files = len(files)
    total_lines = 0
    for file in files[:20]:
        try:
            file_res = requests.get(file['url'], headers=headers)
            file_res.raise_for_status()
            content = base64.b64decode(file_res.json().get('content', '')).decode('utf-8', errors='ignore')
            total_lines += len(content.splitlines())
        except Exception as e:
            print(f"Error fetching/decoding file {file.get('path', file.get('url'))}: {e}")
            continue
    if total_files > 20 and total_lines > 0:
        total_lines = round(total_lines * (total_files / 20))
    return {
        'totalFiles': total_files,
        'totalLines': total_lines
    }

def analyze_repo_full(owner, repo, github_token=None):
    headers = {'Authorization': f'token {github_token}'} if github_token else {}
    # Get branches
    branches_res = requests.get(f'https://api.github.com/repos/{owner}/{repo}/branches', headers=headers)
    branches_res.raise_for_status()
    branches = [b['name'] for b in branches_res.json()]
    # Get languages
    languages_res = requests.get(f'https://api.github.com/repos/{owner}/{repo}/languages', headers=headers)
    languages_res.raise_for_status()
    languages = languages_res.json()
    # Get file tree
    tree_url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1'
    tree_res = requests.get(tree_url, headers=headers)
    tree_res.raise_for_status()
    files = [item for item in tree_res.json().get('tree', []) if item.get('type') == 'blob']
    total_files = len(files)
    total_lines = 0
    for file in files[:20]:
        file_res = requests.get(file['url'], headers=headers)
        file_res.raise_for_status()
        content = base64.b64decode(file_res.json().get('content', '')).decode('utf-8', errors='ignore')
        total_lines += len(content.splitlines())
    if total_files > 20 and total_lines > 0:
        total_lines = round(total_lines * (total_files / 20))
    return {
        'branches': branches,
        'languages': languages,
        'totalFiles': total_files,
        'totalLines': total_lines
    }
