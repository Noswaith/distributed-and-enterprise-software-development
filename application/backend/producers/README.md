# G43 — Marketplace automation

Python job workers connect Camunda 8 SaaS to a shared local SQLite database for producer product listing, inventory management and catalogue browsing/searching. The 13 job types use the `g43-` prefix to reduce clashes on the teaching cluster.

## Setup (Windows PowerShell)

From the repository root:

```powershell
cd application/backend/producers
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Skip the copy if `.env` already exists. Fill `.env` with your authorised Camunda REST address, client ID and secret, OAuth URL and token audience. Keep downloaded credentials outside the repository.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py --check
.\.venv\Scripts\python.exe main.py
```

Deploy the BPMN and its associated forms together from each of the three folders under `diagrams/automation/`. Start the relevant process, then complete its user tasks in Tasklist. Keep the worker running while executing processes; use Operate to inspect progress. Only run one group's worker instance against its job types at a time when using a local database.

## Files and limitations

- `logic.py`: listing, validation, simulated organic certification and persistence.
- `inventory_logic.py`: stock and seasonal availability updates.
- `catalogue_logic.py`: category/keyword searches, prices and availability.
- `main.py` and `workers.py`: SDK configuration and job registration.
- `test_*.py`: offline unit tests.

`products.sqlite3` is created locally when required; start by publishing a product before testing inventory or catalogue. Credentials, databases and virtual environments must not be committed. The prototype uses simulated certification, simplified sales rules and no order reservations. Executable diagrams are separate from the group's conceptual BPMN models.
