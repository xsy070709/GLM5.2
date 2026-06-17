import csv
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


BASE = "https://arena.ai"
OUT = Path("data")


PAGES = [
    ("overview", "/leaderboard", "Leaderboard Overview"),
    ("agent", "/leaderboard/agent", "Agent Arena"),
    ("text_overall", "/leaderboard/text", "Text Arena Overall"),
    ("text_expert", "/leaderboard/text/expert", "Text Arena Expert"),
    ("text_hard_prompts", "/leaderboard/text/hard-prompts", "Text Arena Hard Prompts"),
    ("text_coding", "/leaderboard/text/coding", "Text Arena Coding"),
    ("text_math", "/leaderboard/text/math", "Text Arena Math"),
    ("text_creative_writing", "/leaderboard/text/creative-writing", "Text Arena Creative Writing"),
    ("text_instruction_following", "/leaderboard/text/instruction-following", "Text Arena Instruction Following"),
    ("text_longer_query", "/leaderboard/text/longer-query", "Text Arena Longer Query"),
    ("webdev_overall", "/leaderboard/code/webdev", "Code Arena WebDev Overall"),
    ("webdev_labs", "/leaderboard/code/webdev?rankBy=labs", "Code Arena WebDev Labs"),
]


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        text = data.strip()
        if text:
            self.parts.append(text)


def fetch(path: str) -> str:
    url = BASE + path
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 GLM5.2-analysis",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=40) as resp:
        return resp.read().decode("utf-8", errors="replace")


def html_to_lines(html: str) -> list[str]:
    parser = TextExtractor()
    parser.feed(html)
    lines = []
    for item in parser.parts:
        item = re.sub(r"\s+", " ", item).strip()
        if item:
            lines.append(item)
    return lines


def find_target_blocks(lines: list[str], targets: list[str], before=18, after=26) -> list[dict]:
    blocks = []
    lowered = [line.lower() for line in lines]
    for target in targets:
        needle = target.lower()
        for i, line in enumerate(lowered):
            if needle in line:
                lo = max(0, i - before)
                hi = min(len(lines), i + after + 1)
                blocks.append(
                    {
                        "target": target,
                        "index": i,
                        "start": lo,
                        "end": hi,
                        "lines": lines[lo:hi],
                    }
                )
    return blocks


def extract_row(lines: list[str], target: str) -> dict:
    """Best-effort extraction for Arena ranking pages.

    The public HTML exposes the React-rendered table as a flat text stream.
    Around a model name the row follows a stable order:
    rank, rank spread, model, lab/license, score, votes/price/context.
    This function preserves the raw window and extracts the common fields.
    """
    target_l = target.lower()
    idx = next((i for i, line in enumerate(lines) if target_l in line.lower()), None)
    if idx is None:
        return {"found": False}

    window = lines[max(0, idx - 8) : min(len(lines), idx + 16)]
    rank = None
    for item in reversed(lines[max(0, idx - 8) : idx]):
        if re.fullmatch(r"\d+", item):
            rank = int(item)
            break

    score = None
    votes = None
    price = None
    context = None
    for item in lines[idx + 1 : min(len(lines), idx + 16)]:
        if score is None and re.match(r"^-?\d+(\.\d+)?(%?)\s*[±+]", item):
            score = item
            continue
        if votes is None:
            m = re.match(r"^([\d,]+)(\$.*)?$", item)
            if m:
                votes = m.group(1)
                tail = m.group(2) or ""
                if "$" in tail:
                    price = tail
                continue
        if context is None and re.fullmatch(r"(\d+(\.\d+)?[KMB]|N/A|[\d.]+M)", item):
            context = item

    return {
        "found": True,
        "rank": rank,
        "score": score,
        "votes_or_sessions": votes,
        "price": price,
        "context": context,
        "window": window,
    }


def main() -> int:
    OUT.mkdir(exist_ok=True)
    summary = []
    csv_rows = []

    for key, path, title in PAGES:
        html = fetch(path)
        html_path = OUT / f"{key}.html"
        txt_path = OUT / f"{key}.txt"
        html_path.write_text(html, encoding="utf-8")

        lines = html_to_lines(html)
        txt_path.write_text("\n".join(lines), encoding="utf-8")

        targets = ["glm-5.2 (max)", "GLM 5.2 (Max)"]
        blocks = find_target_blocks(lines, targets)
        block_path = OUT / f"{key}_glm52_blocks.json"
        block_path.write_text(json.dumps(blocks, ensure_ascii=False, indent=2), encoding="utf-8")

        target = "GLM 5.2 (Max)" if key == "agent" else "glm-5.2 (max)"
        row = extract_row(lines, target)
        row.update({"key": key, "path": path, "title": title})
        summary.append(row)
        csv_rows.append(
            {
                "key": key,
                "title": title,
                "url": BASE + path,
                "found": row.get("found"),
                "rank": row.get("rank"),
                "score": row.get("score"),
                "votes_or_sessions": row.get("votes_or_sessions"),
                "price": row.get("price"),
                "context": row.get("context"),
            }
        )

    (OUT / "arena_glm52_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (OUT / "arena_glm52_summary.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "key",
                "title",
                "url",
                "found",
                "rank",
                "score",
                "votes_or_sessions",
                "price",
                "context",
            ],
        )
        writer.writeheader()
        writer.writerows(csv_rows)

    print(json.dumps(csv_rows, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
