#!/usr/bin/env python3
"""Olympic Hockey Knockout Bracket Simulator.

Simulates the 12-team Olympic hockey knockout bracket N times using Elo ratings
to determine the probability of each team finishing in each position.
"""

import argparse
import csv
import random
from collections import defaultdict


def load_teams(csv_path):
    """Load teams from a CSV file with columns: team, rating, seed."""
    teams = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            teams.append({
                "team": row["team"],
                "rating": int(row["rating"]),
                "seed": int(row["seed"]),
            })
    teams.sort(key=lambda t: t["seed"])
    return teams


def load_results(csv_path):
    """Load completed game results from a CSV file.

    Returns a dict keyed by frozenset of team names, mapping to the winner's name.
    """
    results = {}
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            team_a = row["team_a"].strip()
            team_b = row["team_b"].strip()
            winner = row["winner"].strip()
            if winner not in (team_a, team_b):
                raise ValueError(
                    f"Winner '{winner}' must be one of '{team_a}' or '{team_b}'"
                )
            results[frozenset({team_a, team_b})] = winner
    return results


def win_probability(rating_a, rating_b):
    """Return the probability that team A beats team B using the Elo formula."""
    return 1.0 / (1.0 + 10.0 ** ((rating_b - rating_a) / 400.0))


def simulate_game(team_a, team_b, results=None):
    """Simulate a single game, or use a known result. Returns (winner, loser)."""
    if results:
        key = frozenset({team_a["team"], team_b["team"]})
        if key in results:
            winner_name = results[key]
            if winner_name == team_a["team"]:
                return team_a, team_b
            return team_b, team_a
    prob_a = win_probability(team_a["rating"], team_b["rating"])
    if random.random() < prob_a:
        return team_a, team_b
    return team_b, team_a


def get_team_by_seed(teams, seed):
    """Return the team dict with the given seed number."""
    for t in teams:
        if t["seed"] == seed:
            return t
    raise ValueError(f"No team with seed {seed}")


def simulate_tournament(teams, results=None):
    """Simulate one full tournament. Returns dict mapping team name to position."""
    positions = {}

    # Round 1 (Qualification): Seeds 5v12, 6v11, 7v10, 8v9
    r1_matchups = [(5, 12), (6, 11), (7, 10), (8, 9)]
    r1_winners = {}
    r1_losers = []

    for seed_a, seed_b in r1_matchups:
        team_a = get_team_by_seed(teams, seed_a)
        team_b = get_team_by_seed(teams, seed_b)
        winner, loser = simulate_game(team_a, team_b, results)
        r1_winners[(seed_a, seed_b)] = winner
        r1_losers.append(loser)

    # R1 losers finish 9th-12th
    for loser in r1_losers:
        positions[loser["team"]] = "9-12th"

    # Quarterfinals (fixed matchups):
    # Seed 1 vs winner of 8v9
    # Seed 2 vs winner of 7v10
    # Seed 3 vs winner of 6v11
    # Seed 4 vs winner of 5v12
    qf_matchups = [
        (get_team_by_seed(teams, 1), r1_winners[(8, 9)]),
        (get_team_by_seed(teams, 2), r1_winners[(7, 10)]),
        (get_team_by_seed(teams, 3), r1_winners[(6, 11)]),
        (get_team_by_seed(teams, 4), r1_winners[(5, 12)]),
    ]

    qf_winners = []
    qf_losers = []

    for team_a, team_b in qf_matchups:
        winner, loser = simulate_game(team_a, team_b, results)
        qf_winners.append(winner)
        qf_losers.append(loser)

    # QF losers finish 5th-8th
    for loser in qf_losers:
        positions[loser["team"]] = "5-8th"

    # Semifinals: Reseed the 4 QF winners
    # Highest remaining seed vs lowest remaining seed
    # 2nd highest vs 3rd highest (i.e., 2nd lowest vs 2nd highest)
    qf_winners.sort(key=lambda t: t["seed"])
    sf_matchups = [
        (qf_winners[0], qf_winners[3]),  # highest seed vs lowest seed
        (qf_winners[1], qf_winners[2]),  # 2nd highest vs 3rd highest
    ]

    sf_winners = []
    sf_losers = []

    for team_a, team_b in sf_matchups:
        winner, loser = simulate_game(team_a, team_b, results)
        sf_winners.append(winner)
        sf_losers.append(loser)

    # Gold medal game
    gold_winner, gold_loser = simulate_game(sf_winners[0], sf_winners[1], results)
    positions[gold_winner["team"]] = "1st"
    positions[gold_loser["team"]] = "2nd"

    # Bronze medal game
    bronze_winner, bronze_loser = simulate_game(sf_losers[0], sf_losers[1], results)
    positions[bronze_winner["team"]] = "3rd"
    positions[bronze_loser["team"]] = "4th"

    return positions


def run_simulations(teams, n, results=None):
    """Run n tournament simulations and accumulate position counts."""
    position_labels = ["1st", "2nd", "3rd", "4th", "5-8th", "9-12th"]
    counts = defaultdict(lambda: defaultdict(int))

    for _ in range(n):
        tournament_results = simulate_tournament(teams, results)
        for team_name, position in tournament_results.items():
            counts[team_name][position] += 1

    return counts, position_labels


def print_results(teams, counts, position_labels, n):
    """Print a formatted results table."""
    max_name_len = max(len(t["team"]) for t in teams)
    col_width = 8

    # Header
    header = f"{'Team':<{max_name_len}}  "
    header += "  ".join(f"{label:>{col_width}}" for label in position_labels)
    print(header)
    print("-" * len(header))

    # Rows sorted by seed
    for team in sorted(teams, key=lambda t: t["seed"]):
        name = team["team"]
        row = f"{name:<{max_name_len}}  "
        for label in position_labels:
            count = counts[name][label]
            pct = 100.0 * count / n
            row += f"{pct:>{col_width}.1f}%  "
        print(row)

    # Verification: column sums
    print()
    totals_row = f"{'Total':<{max_name_len}}  "
    for label in position_labels:
        total = sum(counts[t["team"]][label] for t in teams)
        pct = 100.0 * total / n
        totals_row += f"{pct:>{col_width}.1f}%  "
    print(totals_row)


def main():
    parser = argparse.ArgumentParser(
        description="Simulate Olympic hockey knockout bracket using Elo ratings."
    )
    parser.add_argument("csv_file", help="Path to CSV file with team, rating, seed columns")
    parser.add_argument(
        "--simulations", "-n", type=int, default=10000,
        help="Number of simulations to run (default: 10000)"
    )
    parser.add_argument(
        "--results", "-r", default=None,
        help="Path to CSV file with completed game results (team_a, team_b, winner)"
    )
    args = parser.parse_args()

    teams = load_teams(args.csv_file)
    print(f"Loaded {len(teams)} teams from {args.csv_file}")

    results = None
    if args.results:
        results = load_results(args.results)
        print(f"Loaded {len(results)} completed game result(s) from {args.results}")

    print(f"Running {args.simulations:,} simulations...\n")

    counts, position_labels = run_simulations(teams, args.simulations, results)
    print_results(teams, counts, position_labels, args.simulations)


if __name__ == "__main__":
    main()
