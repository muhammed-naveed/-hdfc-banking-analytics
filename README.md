# HDFC Retail Banking Analytics

**Student:** Naveed (edit if needed)  
**Course/Batch:** Add your course or batch

## Project question
Which customers may leave, which loans may default, and what should the bank prioritize?

## About
Classroom project using synthetic banking data. It is not real HDFC Bank data and contains no records about real people. This repository starts with project organization and environment verification; analysis can be added in later stages. Do not place supplied database files, exports, or other banking data in Git.

## Repository structure

- `data/raw/` and `data/processed/`: local data locations; contents are ignored by Git.
- `sql/setup/` and `sql/practice/`: SQL setup and practice scripts.
- `backups/`: local database backups; ignored by Git.
- `notebooks/`: analysis and setup notebooks.
- `reports/figures/`: report figures.
- `dashboard/`: future dashboard work.
- `evidence/`: submission screenshots and evidence.

## Tools
Python, Git, GitHub, Jupyter, and SQL. MySQL may be used in later stages.

## Setup (Windows PowerShell)

1. Install Python 3.10 or newer and Git.
2. Create and activate an environment from the repository root:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. Start Jupyter with `jupyter notebook` and open `notebooks/00_repository_verification.ipynb`. Run all cells.

If PowerShell blocks activation, use `.venv\Scripts\activate.bat` from Command Prompt instead. The `requirements.txt` versions reflect the environment used to prepare this repository and may require a compatible Python release.

## Configuration
Copy `.env.example` to `.env` only if a later task requires local credentials. Replace placeholders locally. `.env` is ignored by Git; never commit passwords or keys.

## Data handling
Synthetic CSV files or databases supplied separately are not copied into this repository and must not be committed or uploaded. The day-one task requires setup verification only; do not load the supplied banking data in this notebook.

## Progress
- Day 1: repository structure, Git ignore rules, project documentation, dependencies, and setup verification notebook.
