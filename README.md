# ❄ FROSTBYTE — Hackathon Management & Intelligence Platform

A winter-themed hackathon organiser dashboard built with **Python, Streamlit and SQLite**. It supports team registration, judge management, validated scoring, duplicate-score prevention, automatic rankings and criterion-level analytics.

## Features

- Register teams with a unique team name, project title, member names and contact.
- Add judges and their organisations.
- Submit four scores per evaluation: innovation, technical, presentation and impact (0–10).
- Database-level protection against a judge scoring the same team twice.
- Automatic average-score leaderboard with deterministic tie-breaking.
- Interactive Plotly charts: evaluation coverage, criterion averages, score distributions and team radar profile.
- CSV exports for leaderboard and detailed evaluations.
- Optional sample data for demonstrations.

## Technology

Python · Streamlit · SQLite · Pandas · Plotly · Git · GitHub

## Run locally

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd frostbyte_hackathon
```

### 2. Create and activate a virtual environment

**Windows PowerShell**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Launch

```bash
streamlit run app.py
```

The application creates `hackathon.db` automatically on first launch.

## Database design

### `teams`
| Column | Purpose |
|---|---|
| team_id | Primary key |
| team_name | Unique team name |
| project_title | Project title |
| member_names | Comma-separated member names |
| contact | Team contact |

### `judges`
| Column | Purpose |
|---|---|
| judge_id | Primary key |
| judge_name | Judge name |
| organisation | Judge organisation |

### `scores`
| Column | Purpose |
|---|---|
| score_id | Primary key |
| team_id | Foreign key to teams |
| judge_id | Foreign key to judges |
| innovation | 0–10 |
| technical | 0–10 |
| presentation | 0–10 |
| impact | 0–10 |

The database enforces `UNIQUE(team_id, judge_id)`, score range checks, and foreign-key relationships.

## Scoring logic

For each judge's evaluation:

`Evaluation average = (Innovation + Technical + Presentation + Impact) / 4`

For each team:

`Team average = average of all submitted evaluation averages`

Teams are ordered by team average (descending), then total points (descending), then team name (ascending). Teams without scores remain visible but unranked (blank average).

## Suggested demo flow

1. Open Command Centre and explain the live metrics.
2. Register two teams.
3. Add two judges.
4. Submit evaluations for both teams.
5. Attempt to submit a duplicate evaluation for the same judge/team pair and show the validation message.
6. Open Leaderboard and Analytics.
7. Download the CSV report.

For a quick presentation, use **Data & Reports → Load sample data**. Sample data is optional and is not required for normal operation.

## Git workflow (required by the lab)

After creating your GitHub repository and adding its remote:

```bash
git init
git add .
git commit -m "Initial commit: FROSTBYTE hackathon management app"
git branch -M main
git remote add origin <YOUR_GITHUB_REPOSITORY_URL>
git push -u origin main

git switch -c feature/analytics-and-csv-reports
# Make / review the enhancement, then:
git add .
git commit -m "Add analytics dashboard and CSV exports"
git push -u origin feature/analytics-and-csv-reports
```

Submit the GitHub repository URL and mention the feature branch in your lab report.

## AI-assisted development disclosure

AI tools (ChatGPT / GitHub Copilot / Claude Code) were used as development assistants to:
- translate the assignment into application modules and acceptance criteria;
- draft the SQLite schema and validation constraints;
- scaffold Streamlit pages, forms and data visualisations;
- review edge cases such as duplicate evaluations and invalid scores;
- help prepare documentation and the Git workflow.

The generated code must still be run, reviewed and tested by the student. In the viva, be prepared to explain the schema, primary/foreign keys, unique constraint, average-score calculation, and how Streamlit interacts with SQLite.

## Limitations / future enhancements

- Authentication and role-based access are not included in this academic prototype.
- Contact details are stored locally; do not put real sensitive personal data in a public demo.
- Possible extensions: judge login, team edit workflow, audit log, event configuration, PDF certificates and deployment.
