import os
import sys
import json
import requests

def generate_mock_sarif():
    """Generates a minimal valid SARIF file for the GitHub Security tab."""
    sarif_data = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0-rtm.5.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "SecureScan Demo",
                    "rules": [{
                        "id": "DEMO-001",
                        "shortDescription": {"text": "Hardcoded Secret (Mock)"}
                    }]
                }
            },
            "results": [{
                "ruleId": "DEMO-001",
                "message": {"text": "A mock hardcoded secret was detected."},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": "app.py"}, # Assumes you have a dummy app.py
                        "region": {"startLine": 2}
                    }
                }]
            }]
        }]
    }
    with open("results.sarif", "w") as f:
        json.dump(sarif_data, f)
    print("✅ Generated mock results.sarif")

def post_pr_comment():
    """Posts a native commit suggestion to the PR."""
    repo = os.getenv("GITHUB_REPOSITORY")
    token = os.getenv("GITHUB_TOKEN")
    event_path = os.getenv("GITHUB_EVENT_PATH")

    if not all([repo, token, event_path]):
        print("⚠️ Not running in a PR context or missing token. Skipping comment.")
        return

    with open(event_path, "r") as f:
        event_data = json.load(f)
        
    pr_number = event_data.get("pull_request", {}).get("number")
    commit_id = event_data.get("pull_request", {}).get("head", {}).get("sha")

    if not pr_number:
        return

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    # The Markdown block that creates the 1-click apply button
    body_markdown = (
        "### 🛑 SecureScan Guardrail: [CRITICAL] Finding\n"
        "**Risk:** Mock hardcoded secret detected.\n\n"
        "#### Suggested Fix:\n"
        "```suggestion\n"
        "api_key = os.getenv('API_KEY')\n"
        "```"
    )

    payload = {
        "commit_id": commit_id,
        "event": "COMMENT",
        "comments": [{
            "path": "app.py", # Must match a file modified in the PR
            "line": 2,        # Must match a modified line in the PR
            "body": body_markdown
        }]
    }

    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}/reviews"
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        print(f"✅ Posted mock commit suggestion to PR #{pr_number}")
    else:
        print(f"❌ Failed to post comment: {response.text}")

def main():
    print("🚀 Starting Mock SecureScan Engine...")
    generate_mock_sarif()
    post_pr_comment()
    
    # Simulate the hard gate failing the build
    print("🛑 Failing the build to simulate a CRITICAL finding block.")
    sys.exit(1)

if __name__ == "__main__":
    main()