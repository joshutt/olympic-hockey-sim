# Olympic Hockey Knockout Simulator

Monte Carlo simulator for the 12-team Olympic hockey knockout bracket. Uses Elo ratings to project each team's probability of finishing in each position (gold, silver, bronze, 4th, 5-8th, 9-12th) across 10,000 simulated tournaments.

Supports locking in completed game results so projections can be updated as the real tournament progresses.

## Bracket Structure

```
Round 1 (Qualification)        Quarterfinals           Semifinals         Medal Games
Seeds 1-4 get byes
                            ┌─ Seed 1 ──────┐
Seed 5  vs Seed 12 ─── W ──┤                ├─── W ─┐
                            └─ Seed 4 ──────┘       │
                                                     ├── Reseeded ── Gold/Silver
                            ┌─ Seed 2 ──────┐       │
Seed 7  vs Seed 10 ─── W ──┤                ├─── W ─┘
                            └─ Seed 3 ──────┘

Seed 6  vs Seed 11          Semifinal losers ──────── Bronze/4th
Seed 8  vs Seed 9
```

Semifinals are reseeded: the highest remaining seed plays the lowest, and the 2nd highest plays the 3rd highest.

## Requirements

Python 3 (standard library only, no external dependencies).

## Usage

```bash
python hockey_sim.py teams.csv
```

### Options

| Flag | Description |
|------|-------------|
| `-n`, `--simulations` | Number of simulations (default: 10,000) |
| `-r`, `--results` | CSV file with completed game results |

### Examples

```bash
# Run with default 10,000 simulations
python hockey_sim.py teams.csv

# Run 100,000 simulations for tighter estimates
python hockey_sim.py teams.csv -n 100000

# Lock in completed results and simulate remaining games
python hockey_sim.py teams.csv -r results.csv
```

## Input Files

### teams.csv

| Column | Description |
|--------|-------------|
| `team` | Team name |
| `rating` | Elo rating |
| `seed` | Tournament seed (1-12) |

```csv
team,rating,seed
Canada,2658,1
USA,2652,2
Slovakia,2306,3
Finland,2425,4
Switzerland,2432,5
Germany,2198,6
Sweden,2559,7
Czechia,2431,8
Denmark,2103,9
Latvia,2134,10
France,1898,11
Italy,1896,12
```

### results.csv

| Column | Description |
|--------|-------------|
| `team_a` | First team in the matchup |
| `team_b` | Second team in the matchup |
| `winner` | Winning team (must match one of team_a or team_b) |

```csv
team_a,team_b,winner
Switzerland,Italy,Switzerland
Sweden,Latvia,Sweden
Germany,France,Germany
Czechia,Denmark,Czechia
```

Add rows as games are completed. The simulator will use actual results for completed games and simulate the rest.

## How It Works

Game outcomes are determined by the standard Elo win probability formula:

```
P(A wins) = 1 / (1 + 10^((Rb - Ra) / 400))
```

Each simulation draws a random number and compares it against this probability to determine the winner. The tournament is simulated 10,000 times (by default) and the frequency of each finishing position is reported.
