#!/bin/sh
# Create the GitHub repo (if missing) and push this repository.
# GitHub no longer accepts account passwords for API or git-over-HTTPS;
# use a Personal Access Token (classic, "repo" scope):
#   GH_TOKEN=ghp_xxx sh scripts/push_github.sh
# or log in with `gh auth login` first (no GH_TOKEN needed).
set -e
cd "$(dirname "$0")/.."
OWNER=mf417
REPO=c2s-mainline

if [ -n "${GH_TOKEN:-}" ]; then
    if ! curl -sf -H "Authorization: Bearer $GH_TOKEN" \
         "https://api.github.com/repos/$OWNER/$REPO" >/dev/null; then
        curl -sf -X POST -H "Authorization: Bearer $GH_TOKEN" \
             https://api.github.com/user/repos \
             -d "{\"name\":\"$REPO\",\"description\":\"Mainline Linux (Exynos 990) for Samsung Galaxy Note 20 Ultra (c2s)\",\"private\":false}" \
             >/dev/null
        echo "created $OWNER/$REPO"
    fi
    git push "https://x-access-token:$GH_TOKEN@github.com/$OWNER/$REPO.git" HEAD:main
else
    git push git@github.com:"$OWNER/$REPO.git" HEAD:main
fi
