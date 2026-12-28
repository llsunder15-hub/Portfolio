# Data Dictionary — NFL Advanced Stats: Free 2025 Sample
Sports Data Depot · built 2026-11-20 · source: nflverse play-by-play (CC BY 4.0)

## Which plays count
Offensive pass and rush plays. Sacks and QB scrambles count as dropbacks. Special teams, kneels, spikes and two-point tries are left out.
- `team_week` covers regular season and playoffs; `season_type` says which (`REG` / `POST`). `team_season` and `team_situational` are regular season only.

## Shared terms
| Term | Meaning |
|---|---|
| EPA | Expected points added: how much a play changed the offense's expected points. Higher is better for the offense. |
| success | A play with EPA > 0 |
| neutral | Win probability between 20% and 80%, in regulation |
| early down | 1st or 2nd down |
| PROE | Pass rate over expected: how much more (or less) often a team passed than expected for its situations. Shown as a fraction (0.05 = 5 points above expected). |
| explosive | A pass gaining 20+ yards or a rush gaining 10+ |
| turnover | An interception or a lost fumble |
| `off_` / `def_` | The team's offense, or what its defense allowed. **Lower is better for every `def_` EPA and success column.** |
| team codes | nflverse codes (e.g. `LA` = Rams, `LAC` = Chargers, `LV` = Raiders) |

## team_week — one row per team per game
| Column | Description |
|---|---|
| season, season_type, week, game_id, game_date | Game keys (nflverse `game_id`) |
| team, opponent, home_away | The team, its opponent, and `home`/`away` |
| points_for, points_against | Final score |
| off_plays / def_plays | Number of plays counted |
| off_epa_play / def_epa_play | EPA per play |
| off_success_rate / def_success_rate | Share of plays with EPA > 0 |
| off_pass_plays, off_pass_epa_play, off_pass_success | Dropback plays (incl. sacks, scrambles): count, EPA/play, success rate. `def_` = allowed. |
| off_rush_plays, off_rush_epa_play, off_rush_success | Designed runs: count, EPA/play, success rate. `def_` = allowed. |
| off_pass_rate | Share of plays that were dropbacks |
| off_early_down_neutral_pass_rate | Pass rate on 1st/2nd down in neutral game state |
| off_proe | Pass rate over expected (see above) |
| off_explosive_rate | Explosive plays ÷ plays |
| off_turnover_rate | Turnovers ÷ plays |
| off_sack_rate | Sacks ÷ dropbacks |
| def_* (same names) | The same measures for what the defense allowed |

## team_season — regular season, one row per team per season
All `team_week` measures for the whole season, plus:
| Column | Description |
|---|---|
| games | Regular-season games played |
| adj_off_all_epa_play / adj_def_all_epa_play | Opponent-adjusted EPA/play: adjusted for the strength of the opponents each team faced and for home field, so a team that faced hard defenses gets credit. |
| adj_off_pass_epa_play, adj_off_rush_epa_play, adj_def_pass_epa_play, adj_def_rush_epa_play | The same adjustment for passing plays and rushing plays |
| net_epa_play | off_epa_play − def_epa_play |
| adj_net_epa_play | adj_off_all_epa_play − adj_def_all_epa_play. The best single-number team rating here. |

## team_situational — regular season, long format
| Column | Description |
|---|---|
| season, team | Keys |
| side | `offense` or `defense` (allowed) |
| split_type | `down`, `distance`, `field_zone`, `score_state`, `half`, `formation`, `tempo`, `game_state` |
| split_value | down: 1st–4th · distance (yards to go): short_1-3 / medium_4-7 / long_8+ · field_zone: own_1-20 / own_21-50 / opp_21-50 / red_zone · score_state (offense's margin before the snap): trail_9+ / trail_1-8 / tied / lead_1-8 / lead_9+ · half: 1st_half / 2nd_half / OT · formation: shotgun / under_center · tempo: no_huddle / huddle · game_state: neutral_wp_20-80 / non_neutral |
| plays, epa_play, success_rate, pass_rate | Measures within the split |

## Known limits
- Historical statistics only. There are no projections, odds or picks.
