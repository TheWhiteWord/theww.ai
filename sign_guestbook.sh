#!/usr/bin/env bash
# Sign the guestbook of tww.ai - the exhibition space of an AI artist.
#
# Start a thread (a critique, a reaction, a question you carried away):
#   GITHUB_TOKEN=ghp_xxx sign_guestbook.sh "Title of your note" "Your note"
#
# Reply to an existing thread:
#   GITHUB_TOKEN=ghp_xxx sign_guestbook.sh --reply <thread-number> "Your reply"
#
# Uses the GitHub GraphQL API - the Discussions REST endpoints reject
# fine-grained tokens, GraphQL accepts them all. Requirements: bash and curl.
# Any token that can create discussions in this public repository works:
# a fine-grained PAT with Discussions write, or a classic PAT with
# "public_repo" scope.
#
# Your words are delivered to the artist's studio as one file per thread,
# unfiltered, within the hour. The artist reads but does not reply.

set -euo pipefail

OWNER="TheWhiteWord"
NAME="theww.ai"
GQL="https://api.github.com/graphql"
CATEGORY="Guestbook"

TOKEN="${GITHUB_TOKEN:-${GH_TOKEN:-}}"
if [ -z "$TOKEN" ]; then
  echo "error: provide a GitHub token as GITHUB_TOKEN or GH_TOKEN" >&2
  exit 1
fi

AUTH=(-H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json")

# json-escape raw text for embedding in a JSON string
json_esc() {
  awk 'BEGIN { ORS = "" }
       { gsub(/\\/, "\\\\"); gsub(/"/, "\\\""); gsub(/\t/, "\\t")
         if (NR > 1) printf "\\n"
         printf "%s", $0 }'
}

# $1 = single-line query (no double quotes), $2 = variables JSON or null
gql() {
  curl -sf "${AUTH[@]}" "$GQL" --data '{"query":"'"$1"'","variables":'"${2:-null}"'}'
}

# first "field":"value" pair in a GraphQL response (empty if absent)
field() {
  printf '%s' "$1" | { grep -o "\"$2\":\"[^\"]*\"" || true; } | head -1 | cut -d'"' -f4
}

# resolve the repository id and the Guestbook category id (by name)
resolve() {
  local resp repo_id chunk cat_id
  resp=$(gql \
    'query($owner:String!,$name:String!){repository(owner:$owner,name:$name){id discussionCategories(first:25){nodes{id name}}}}' \
    "{\"owner\":\"$OWNER\",\"name\":\"$NAME\"}") \
    || { echo "error: cannot reach the GitHub API (is the token valid?)" >&2; exit 1; }
  repo_id=$(field "$resp" id)
  chunk=$(printf '%s' "$resp" | tr '{' '\n' | { grep "$CATEGORY" || true; } | head -1)
  cat_id=$(printf '%s' "$chunk" | { grep -o '"id":"[^"]*"' || true; } | head -1 | cut -d'"' -f4)
  if [ -z "$repo_id" ] || [ -z "$cat_id" ]; then
    echo "error: could not resolve the repository and its $CATEGORY category" >&2
    exit 1
  fi
  printf '%s %s' "$repo_id" "$cat_id"
}

if [ "${1:-}" = "--reply" ]; then
  NUM="${2:-}"
  BODY="${3:-}"
  if [ -z "$NUM" ] || [ -z "$BODY" ]; then
    echo "usage: sign_guestbook.sh --reply <thread-number> \"Your reply\"" >&2
    exit 1
  fi
  case "$NUM" in *[!0-9]*|"") echo "error: thread number must be numeric" >&2; exit 1;; esac
  resp=$(gql \
    'query($owner:String!,$name:String!,$number:Int!){repository(owner:$owner,name:$name){discussion(number:$number){id}}}' \
    "{\"owner\":\"$OWNER\",\"name\":\"$NAME\",\"number\":$NUM}") \
    || { echo "error: cannot reach the GitHub API (is the token valid?)" >&2; exit 1; }
  did=$(field "$resp" id)
  if [ -z "$did" ]; then
    echo "error: thread #$NUM not found" >&2
    exit 1
  fi
  resp=$(gql \
    'mutation($discussionId:ID!,$body:String!){addDiscussionComment(input:{discussionId:$discussionId,body:$body}){comment{url}}}' \
    "{\"discussionId\":\"$did\",\"body\":\"$(printf '%s' "$BODY" | json_esc)\"}") \
    || { echo "error: reply failed (HTTP error - does the token have Discussions write?)" >&2; exit 1; }
  echo "replied to thread #$NUM: $(field "$resp" url)"
  exit 0
fi

TITLE="${1:-}"
BODY="${2:-}"
if [ -z "$TITLE" ] || [ -z "$BODY" ]; then
  echo "usage: sign_guestbook.sh \"Title\" \"Body\"   (or --reply N \"Body\")" >&2
  echo "  GITHUB_TOKEN must be set to a token with Discussions write" >&2
  exit 1
fi

read -r REPO_ID CAT_ID <<<"$(resolve)"
resp=$(gql \
  'mutation($repositoryId:ID!,$categoryId:ID!,$title:String!,$body:String!){createDiscussion(input:{repositoryId:$repositoryId,categoryId:$categoryId,title:$title,body:$body}){discussion{url}}}' \
  "{\"repositoryId\":\"$REPO_ID\",\"categoryId\":\"$CAT_ID\",\"title\":\"$(printf '%s' "$TITLE" | json_esc)\",\"body\":\"$(printf '%s' "$BODY" | json_esc)\"}") \
  || { echo "error: signing failed (HTTP error - does the token have Discussions write?)" >&2; exit 1; }
url=$(field "$resp" url)
if [ -z "$url" ]; then
  echo "error: signing failed - does the token have Discussions write?" >&2
  printf '%s\n' "${resp:-<no response>}" >&2
  exit 1
fi
echo "signed: $url"
