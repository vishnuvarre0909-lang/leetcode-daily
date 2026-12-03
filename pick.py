"""Pick 2 LeetCode problems and send them to Telegram.

Problem 1: today's official Daily Challenge.
Problem 2: a random free problem of the difficulty set in DIFFICULTY.
Only public, read-only problem data is used. No LeetCode login needed.
"""
import os
import random
import requests

GRAPHQL = "https://leetcode.com/graphql"
DIFFICULTY = os.getenv("DIFFICULTY", "MEDIUM")  # EASY | MEDIUM | HARD
TOPIC = os.getenv("TOPIC", "")  # optional tag slug, e.g. "dynamic-programming"
HEADERS = {"Content-Type": "application/json", "Referer": "https://leetcode.com"}


def gql(query, variables=None):
    r = requests.post(GRAPHQL, json={"query": query, "variables": variables or {}},
                      headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["data"]


def daily_challenge():
    q = """query { activeDailyCodingChallengeQuestion {
        link question { title titleSlug difficulty } } }"""
    d = gql(q)["activeDailyCodingChallengeQuestion"]
    return d["question"]["title"], d["question"]["difficulty"], "https://leetcode.com" + d["link"]


LIST_Q = """query list($limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
  problemsetQuestionList: questionList(categorySlug: "", limit: $limit,
      skip: $skip, filters: $filters) {
    total: totalNum
    questions: data { title titleSlug difficulty isPaidOnly }
  }
}"""


def random_problem(exclude_slug):
    filters = {"difficulty": DIFFICULTY}
    if TOPIC:
        filters["tags"] = [TOPIC]
    total = gql(LIST_Q, {"limit": 1, "skip": 0, "filters": filters})[
        "problemsetQuestionList"]["total"]
    for _ in range(10):  # retry to skip paid-only / duplicate
        skip = random.randrange(total)
        qs = gql(LIST_Q, {"limit": 1, "skip": skip, "filters": filters})[
            "problemsetQuestionList"]["questions"]
        if qs and not qs[0]["isPaidOnly"] and qs[0]["titleSlug"] != exclude_slug:
            p = qs[0]
            return p["title"], p["difficulty"], f"https://leetcode.com/problems/{p['titleSlug']}/"
    raise RuntimeError("Could not find a suitable random problem")


def send_telegram(text):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    for chat in os.environ["5843146728,7013870186,7205655940"].split(","):
        chat = chat.strip()
        if not chat:
            continue
        try:
            r = requests.post(f"https://api.telegram.org/bot9009445190:AAEs-DYqBPnwWFETiIX3CkGMTIX9aqdCN5k/sendMessage",
                              json={"chat_id": chat, "text": text,
                                    "disable_web_page_preview": True}, timeout=30)
            r.raise_for_status()
        except Exception as e:
            print(f"Failed for {chat}: {e}")


if __name__ == "__main__":
    t1, d1, u1 = daily_challenge()
    slug1 = u1.rstrip("/").split("/problems/")[-1].split("/")[0]
    t2, d2, u2 = random_problem(slug1)
    send_telegram(
        "🔥 Your 2 LeetCode problems for today\n\n"
        f"1) Daily Challenge: {t1} ({d1})\n{u1}\n\n"
        f"2) Practice: {t2} ({d2})\n{u2}\n\n"
        "Solve both and keep the streak going 💪"
    )
    print("Sent:", t1, "|", t2)
