"""Generate fictional game-night sessions and turn them into a local dashboard."""

import argparse
import csv
import html
import json
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STAGES = ("menu_open", "cart_add", "checkout_start", "order_completed")
CREATE_TABLES = """
CREATE TABLE sessions (
    session_id INTEGER PRIMARY KEY, game_id TEXT NOT NULL,
    device TEXT NOT NULL, load_band TEXT NOT NULL
);
CREATE TABLE events (
    session_id INTEGER NOT NULL REFERENCES sessions(session_id),
    event_name TEXT NOT NULL, second_in_session INTEGER NOT NULL,
    PRIMARY KEY (session_id, event_name, second_in_session)
);
"""


def simulate_game(connection, game_number, sessions_per_game, rng):
    """Insert one game's synthetic sessions, including normal event retries."""
    sessions, events = [], []
    for index in range(sessions_per_game):
        session = (game_number - 1) * sessions_per_game + index
        device = rng.choices(["iOS", "Android"], [0.57, 0.43])[0]
        load = rng.choices(["Peak", "Off-peak"], [0.38, 0.62])[0]
        sessions.append((session, f"Game {game_number:02d}", device, load))
        # Bake in a checkout reliability issue to demonstrate how to diagnose one.
        completion = {("iOS", "Peak"): .73, ("Android", "Peak"): .53,
                      ("iOS", "Off-peak"): .85, ("Android", "Off-peak"): .81}
        second = rng.randrange(1, 30)
        for name, rate in zip(STAGES, (.81, .66, .84, completion[device, load])):
            if rng.random() >= rate:
                break
            events.append((session, name, second))
            if name != "order_completed" and rng.random() < .07:
                events.append((session, name, second + 1))
            second += rng.randrange(2, 75)
    connection.executemany("INSERT INTO sessions VALUES (?, ?, ?, ?)", sessions)
    connection.executemany("INSERT INTO events VALUES (?, ?, ?)", events)


def build(output, games, sessions_per_game, seed):
    output.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    with sqlite3.connect(":memory:") as connection:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(CREATE_TABLES)
        for game in range(1, games + 1):
            simulate_game(connection, game, sessions_per_game, rng)
        event_count = connection.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        funnel = [dict(row) for row in connection.execute((ROOT / "funnel.sql").read_text())]
    if not funnel:
        raise ValueError("No menu opens were simulated. Increase the number of sessions.")
    for row in funnel:
        counts = [row[stage] for stage in STAGES]
        if counts != sorted(counts, reverse=True):
            raise ValueError(f"Invalid funnel counts: {row}")
    with (output / "funnel.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(funnel[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(funnel)
    totals = {stage: sum(row[stage] for row in funnel) for stage in STAGES}
    metadata = {"games": games, "sessions": games * sessions_per_game,
                "events": event_count, "seed": seed, "totals": totals}
    (output / "summary.json").write_text(json.dumps(metadata, indent=2) + "\n")
    template = (ROOT / "dashboard.html").read_text()
    rendered = template.replace("__FUNNEL_JSON__", json.dumps(funnel))
    headline = f"{metadata['sessions']:,} sessions across {games} fictional games · {event_count:,} events"
    (output / "index.html").write_text(rendered.replace("__SCOPE__", html.escape(headline)))
    print(json.dumps(metadata, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=int, default=24)
    parser.add_argument("--sessions-per-game", type=int, default=5_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=ROOT / "reports")
    args = parser.parse_args()
    if min(args.games, args.sessions_per_game) < 1:
        parser.error("Games and sessions per game must be positive.")
    build(args.output, args.games, args.sessions_per_game, args.seed)


if __name__ == "__main__":
    main()
