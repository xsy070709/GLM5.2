from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "figures"
DATA.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)


TEXT_RANKS = [
    {
        "area": "Text Overall",
        "url": "https://arena.ai/leaderboard/text",
        "updated": "2026-06-16",
        "rank": 25,
        "rank_spread": "8-37",
        "score": "1471±10",
        "model_votes": "3,357",
        "board_size": "6,917,183 votes / 367 models",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Text Arena overall leaderboard.",
    },
    {
        "area": "Expert",
        "url": "https://arena.ai/leaderboard/text/expert",
        "updated": "2026-06-16",
        "rank": 29,
        "rank_spread": "4-85",
        "score": "1489±31",
        "model_votes": "340",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Low sample count; very wide rank spread.",
    },
    {
        "area": "Hard Prompts",
        "url": "https://arena.ai/leaderboard/text/hard-prompts",
        "updated": "2026-06-16",
        "rank": 17,
        "rank_spread": "6-36",
        "score": "1497±13",
        "model_votes": "2,148",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Best text-side non-coding rank after Coding.",
    },
    {
        "area": "Coding",
        "url": "https://arena.ai/leaderboard/text/coding",
        "updated": "2026-06-16",
        "rank": 11,
        "rank_spread": "2-46",
        "score": "1526±20",
        "model_votes": "913",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Strongest Text Arena specialty category.",
    },
    {
        "area": "Math",
        "url": "https://arena.ai/leaderboard",
        "updated": "2026-06-16",
        "rank": None,
        "rank_spread": "-",
        "score": "-",
        "model_votes": "-",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Overview showed no visible GLM-5.2 math rank at capture time.",
    },
    {
        "area": "Creative Writing",
        "url": "https://arena.ai/leaderboard/text/creative-writing",
        "updated": "2026-06-16",
        "rank": 29,
        "rank_spread": "8-57",
        "score": "1445±24",
        "model_votes": "623",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Creative writing placement trails coding and hard prompts.",
    },
    {
        "area": "Instruction Following",
        "url": "https://arena.ai/leaderboard/text/instruction-following",
        "updated": "2026-06-16",
        "rank": 19,
        "rank_spread": "7-43",
        "score": "1468±18",
        "model_votes": "1,122",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Mid-to-upper placement with moderate uncertainty.",
    },
    {
        "area": "Longer Query",
        "url": "https://arena.ai/leaderboard/text/longer-query",
        "updated": "2026-06-16",
        "rank": 19,
        "rank_spread": "6-41",
        "score": "1485±16",
        "model_votes": "1,468",
        "board_size": "",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Similar rank to instruction following.",
    },
]


CODE_AGENT_RANKS = [
    {
        "area": "Code Arena - WebDev Overall",
        "url": "https://arena.ai/leaderboard/code/webdev",
        "updated": "2026-06-16",
        "rank": 2,
        "rank_spread": "2-2",
        "score": "1595+16/-16",
        "model_votes": "1,641",
        "board_size": "381,168 votes / 90 models",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Highest-confidence GLM-5.2 placement captured in this report.",
    },
    {
        "area": "Code Arena - WebDev Labs",
        "url": "https://arena.ai/leaderboard/code/webdev?rankBy=labs",
        "updated": "2026-06-16",
        "rank": 2,
        "rank_spread": "2-2",
        "score": "1595+16/-16",
        "model_votes": "1,641",
        "board_size": "381,168 votes / 90 models",
        "price": "$1.40 / $4.40",
        "context": "1M",
        "note": "Z.ai ranked second among labs for WebDev.",
    },
    {
        "area": "Agent Arena - Overall",
        "url": "https://arena.ai/leaderboard/agent",
        "updated": "2026-06-15",
        "rank": 10,
        "rank_spread": "3-13",
        "score": "Net Improvement 4.37%±2.48%",
        "model_votes": "9,625 sessions",
        "board_size": "748,138 sessions / 27 models",
        "price": "",
        "context": "",
        "note": "Provider shown as Z.ai / MIT / SiliconFlow.",
    },
]


AGENT_SIGNALS = [
    {
        "signal": "Confirmed Success",
        "rank": 3,
        "value": "9.43%±4.52%",
        "interpretation": "Real task completion signal.",
    },
    {
        "signal": "Praise vs Complaint",
        "rank": 3,
        "value": "14.88%±9.11%",
        "interpretation": "User feedback sentiment signal.",
    },
    {
        "signal": "Tool Hallucination",
        "rank": 2,
        "value": "1.86%±0.23%",
        "interpretation": "Arena's signal leaderboard places GLM-5.2 near the top.",
    },
]


def write_csv(path: Path, rows: list[dict]) -> None:
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def save_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def make_text_rank_chart() -> None:
    rows = [row for row in TEXT_RANKS if row["rank"] is not None]
    rows = sorted(rows, key=lambda row: row["rank"], reverse=True)
    labels = [row["area"] for row in rows]
    ranks = [row["rank"] for row in rows]
    colors = ["#2A6F97" if label in {"Coding", "Hard Prompts"} else "#5F6C7B" for label in labels]

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    ax.barh(labels, ranks, color=colors)
    ax.set_xlabel("Arena rank (lower is better)")
    ax.set_title("GLM-5.2 Text Arena category ranks")
    ax.grid(axis="x", alpha=0.25)
    for i, rank in enumerate(ranks):
        ax.text(rank + 0.45, i, f"#{rank}", va="center", ha="left", color="#111111", fontsize=10)
    ax.set_xlim(0, 32)
    fig.tight_layout()
    fig.savefig(FIGURES / "glm52_text_ranks.png", dpi=220)
    plt.close(fig)


def make_agent_signal_chart() -> None:
    labels = [row["signal"] for row in AGENT_SIGNALS]
    ranks = [row["rank"] for row in AGENT_SIGNALS]

    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    bars = ax.bar(labels, ranks, color=["#247BA0", "#70A288", "#F25F5C"])
    ax.invert_yaxis()
    ax.set_ylabel("Signal rank (lower is better)")
    ax.set_title("GLM-5.2 Agent Arena signal placements")
    ax.set_ylim(3.5, 0)
    ax.grid(axis="y", alpha=0.25)
    for bar, rank in zip(bars, ranks):
        ax.text(bar.get_x() + bar.get_width() / 2, rank + 0.08, f"#{rank}", ha="center", va="top")
    fig.tight_layout()
    fig.savefig(FIGURES / "glm52_agent_signals.png", dpi=220)
    plt.close(fig)


def main() -> None:
    all_rows = TEXT_RANKS + CODE_AGENT_RANKS
    write_csv(DATA / "glm52_rankings_corrected.csv", all_rows)
    write_csv(DATA / "glm52_agent_signals.csv", AGENT_SIGNALS)
    save_json(
        DATA / "glm52_rankings_corrected.json",
        {
            "capture_date": "2026-06-17",
            "model": "glm-5.2 (max) / GLM 5.2 (Max)",
            "license": "MIT",
            "license_source": "https://huggingface.co/zai-org/GLM-5.2 and local data/huggingface_glm52_LICENSE",
            "provider": "Z.ai",
            "official_release": {
                "repository": "zai-org/GLM-5.2",
                "source": "https://huggingface.co/zai-org/GLM-5.2",
                "task": "text-generation",
                "library": "transformers",
                "format": "safetensors",
                "languages": ["English", "Chinese"],
                "model_size": "753B params",
                "architecture": "GlmMoeDsaForCausalLM",
                "context": "1M tokens",
                "max_position_embeddings": 1048576,
                "dtype": "bfloat16",
            },
            "text_ranks": TEXT_RANKS,
            "code_agent_ranks": CODE_AGENT_RANKS,
            "agent_signals": AGENT_SIGNALS,
        },
    )
    make_text_rank_chart()
    make_agent_signal_chart()


if __name__ == "__main__":
    main()
