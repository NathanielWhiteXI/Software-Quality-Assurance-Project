Nathaniel White - 100926700  
Justin See - 100865485  
Amir Abou-El-Hassan - 100941542

# Software Quality Assurance Project

This repository contains a simplified banking system developed across Phases 4, 5, and 6 of CSCI 3060U.

## Included project work
- **Phase 4:** Back-end rapid prototype, design notes, and UML assets
- **Phase 5:** White-box unit tests for selected back-end methods
- **Phase 6:** Front-end/back-end integration with Unix shell scripts for daily and weekly operation

## Project structure
- `src/` – front end, back end, parsers, writers, and integration entrypoints
- `tests/` – unit tests, input files, and expected outputs
- `scripts/` – shell and batch scripts for automated runs
- `phase6_sessions/` – seven days of sample front-end session inputs
- `uml/` – UML diagram files used for the design documentation

## Run unit tests
```bash
pytest -q
```

## Run the daily script
```bash
chmod +x scripts/daily.sh
./scripts/daily.sh
```

Optional arguments:
```bash
./scripts/daily.sh <current_in> <master_in> <sessions_dir> <work_dir>
```

## Run the weekly script
```bash
chmod +x scripts/weekly.sh
./scripts/weekly.sh
```

Optional arguments:
```bash
./scripts/weekly.sh <current_in> <master_in> <sessions_root> <output_root>
```

## Notes
- The front end and back end remain separate programs and exchange data only through text files.
- The daily script produces one transaction file per session, merges them, then runs the back end.
- The weekly script repeats that process for seven days and feeds each day’s current accounts output into the next day.
