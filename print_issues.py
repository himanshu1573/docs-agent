import json, sys, urllib.request

issues = []
page = 1
while True:
    url = f"https://api.github.com/repos/kubeflow/docs-agent/issues?state=all&per_page=100&page={page}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github.v3+json"})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        if not data:
            break
        issues.extend(data)
    page += 1

phase1_keywords = ['pipeline', 'milvus', 'ingest', 'chunk', 'embed', 'vector', 'database', 'schema', 'backend', 'data']

phase1_issues = []
for i in issues:
    title = i['title'].lower()
    body = (i.get('body') or '').lower()
    is_pr = "pull_request" in i
    
    # Check if related to phase 1
    if any(k in title for k in phase1_keywords) or any(k in body for k in phase1_keywords):
        phase1_issues.append((i['number'], i['state'], is_pr, i['title']))

print(f"Found {len(phase1_issues)} Phase-1 related issues/PRs:")
for num, state, is_pr, title in sorted(phase1_issues, key=lambda x: x[0]):
    type_str = "PR" if is_pr else "Issue"
    print(f"#{num} [{state}] ({type_str}): {title}")

# Also let's check #10 and #12 specifically
print("\nHighlights:")
for i in issues:
    if i['number'] in (10, 12, 58):
        print(f"#{i['number']} [{i['state']}] (PR={'pull_request' in i}): {i['title']}")
