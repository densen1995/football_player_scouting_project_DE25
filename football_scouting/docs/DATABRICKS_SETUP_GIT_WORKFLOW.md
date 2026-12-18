# Step-by-step run of the project in  Databricks 

 Each step says **what** to do and **why**.


| Step | What |
|---|---|
| 0 | What's needed|
| 1 | Get an API-Football key |
| 2 | Create a databricks account and connect it to a github repo |
| 3 | Bring the code into Databricks (Git folder) |
| 4 | Save the API key as a secret |
| 5 | Run `setup_unity_catalog` |
| 6 | Run the ingestion notebook (first data) |
| 7 | Create the pipeline (bronze → silver → gold) |
| 8 | Run the pipeline and look at the results |
| 9 | **Schedule everything** (pipeline schedule + Jobs) |
| 10 | Create the Streamlit dashboard as a **Databricks App** |
| 11 | Use the dashboard |

---


---

## Step 1 - API-Football key

1. Register at <https://dashboard.api-football.com/register> and log in.
2. On the dashboard you see **your API key**. Copy it. **Never put it in the code or on GitHub.**
3. Check plans and limits on the dashboard. The notebook is set up for the **Pro plan** which was used in this    project
   (7,500 calls per day, recent seasons included). 

Quick test in PowerShell (replace `YOUR_KEY`):
```powershell
curl.exe -H "x-apisports-key: YOUR_KEY" "https://v3.football.api-sports.io/status"
```
Displays the account and how many requests used today.


---
## Step 2 - Push the project to GitHub
> Create the files in a Databricks
> Git folder and commit + push to GitHub from there.


---

## Step 4 - Save the API key as a secret


On the PC with the **Databricks CLI**:

```powershell
# 1. Install the CLI 
winget install Databricks.DatabricksCLI

# 2. Log in (a browser opens). Use the URL of your workspace.
databricks auth login --host https://<your-workspace-url>

# 3. Create a secret scope called "football"
databricks secrets create-scope football

# 4. Save the key (the CLI asks you to paste it)
databricks secrets put-secret football api_football_key
```

> The ingestion notebook then shows
> a text box **api_key** at the top where you can paste the key. That's fine for testing,
> but a secret is the correct way.

---

## Step 5 - Run `setup_unity_catalog` (once)

1. Open `football_scouting/setup_unity_catalog`.
2. Top right: connect to **Serverless** .
3. **Run all**.

**Result:** catalog `football_scouting` with the schemas `bronze`, `silver` and `gold`, and the Volume
`football_scouting.default.raw` with the folders `leagues`, `teams`, `players`, `fixtures` and `_progress`.

> **"CREATE CATALOG" not allowed?** Use the existing `workspace` catalog instead: in your Git folder
> use **Find & Replace** (or do it in VS Code and push) to replace `football_scouting.` with `workspace.`
> and `/Volumes/football_scouting/` with `/Volumes/workspace/` in all files, including `dashboard/app.py`
> (`GOLD = "workspace.gold"`) 

---

## Step 6 - Run the ingestion notebook (first data)

1. Open `football_scouting/ingestion/ingest_api_football`, connect to Serverless.
2. At the top choose **mode = historical** and click **Run all**.
3. Watch the output. You see lines like
   `Premier League (England) - season 2026 (current season - refreshed every run)` and `saved 20 teams`.
   The newest season is loaded first, then it goes back to `FIRST_SEASON`.
4. At the end you see `API calls used in this run: ...`.

- The notebook asks the API which seasons exist
and loads every season from `FIRST_SEASON` (default `2022`) up to the current one:
- **Finished** seasons are loaded **once**. A file `raw/_progress/<league>_<season>.done` remembers that.
- The **current** season is loaded **again on every run**, so goals, minutes and matches stay up to date.
  The gold layer keeps only the newest download of each row.
- Want more history? Lower `FIRST_SEASON` (e.g. `2020`).

**How much data?** One league-season ≈ 30-50 calls. 20 leagues × 5 seasons (2022-2026) ≈ 4,000 calls.
- **Pro plan** (default settings, `MAX_CALLS_PER_RUN = 6000`): everything loads in the first run
  (about an hour). After that, every daily run only refreshes the current seasons (≈ 800 calls).

> **"skipped - not in your API plan"**: the API message tells you which seasons your plan allows.
> Skipped seasons are **not** marked as done, so they load automatically after you upgrade your plan.

---

## Step 7 - Create the pipeline (bronze → silver → gold)

**Why:** one pipeline (Lakeflow Declarative Pipeline) runs all transformations in the right order.
It finds the dependencies itself (bronze before silver before gold).

1. Left menu **Jobs & Pipelines → Create → ETL pipeline**.
2. **Name:** `football_scouting`
3. **Default catalog:** `football_scouting`, **default schema:** `default`
   (our files use full names like `football_scouting.silver.teams`, so this is only a fallback).
4. Choose **Add existing assets** (instead of a sample) and select:
   - **Pipeline root folder:** your Git folder `.../project_testz_data_bricks/football_scouting`
   - **Source code path:** `.../football_scouting/transformations`
   The root folder is important: it makes `from utilities.utils import ...` work in the silver files.
5. **Compute:** Serverless.
6. Pipeline mode: **Triggered** (it runs, processes the new data and stops = cheap).
   
---

## Step 8 - Run the pipeline and look at the results

1. Click **Run pipeline**.
2. Displays the **graph**: `raw_*` (bronze) → silver tables → `dim_*`, `fct_*`, `mart_*` (gold).
3. Click a table to see the rows written and the **data quality** tab
   (expectations such as `player_id_not_null` and how many rows were dropped).
4. Open `football_scouting/explorations/eda_gold` and run it:
   - The data quality checks should output `0` everywhere.

**Streaming in action:** run the pipeline again without new files. The bronze and silver
streaming tables process **0 new rows**, because they only read new files.

> **Pass accuracy:** see the last cell of `eda_gold`. 
---

## Step 9 - Schedule everything

There are two ways to schedule. **Option A** (the pipeline alone);
**Option B** is the complete solution (API call + pipeline). 

### Option A - Schedule only the pipeline

1. Open the pipeline `football_scouting`.
2. Top right: **Schedule** → **Add schedule**.
3. Choose e.g. **Every day at 07:00**, then **Create**.

This refreshes bronze → silver → gold with the files that are in the Volume,
but it does **not** call the API. New data only comes in when the ingestion notebook runs.
That's why we use Option B.

### Option B - Job: ingestion → pipeline (Used)

A **Job** runs several tasks in order. Two jobs: one for the history and one for the live scores.

#### Job 1: `football_daily_history` (every day: new seasons + refresh of the current season)

1. Left menu **Jobs & Pipelines → Create → Job**. Name: `football_daily_history`.
2. **Task 1**
   - Task name: `ingest_history`
   - Type: **Notebook**
   - Path: `football_scouting/ingestion/ingest_api_football` 
   - Compute: **Serverless**
   - Parameters: key `mode`, value `historical`
   - Click **Create task**.
3. **Task 2:** click **+ Add task → Pipeline**
   - Task name: `run_pipeline`
   - Pipeline: `football_scouting`
   - **Depends on:** `ingest_history` 
   - Click **Create task**.
4. Right side panel: **Schedules & Triggers → Add trigger**
   - Trigger type: **Scheduled**
   - Simple: **Every 1 day**, at `06:00`, your time zone (e.g. `Europe/Stockholm`)
   - Or click **Show cron syntax** and use: `0 0 6 * * ?` (every day at 06:00)
   - Click **Save**.
5. **Notifications:** **Job notifications → Add → your e-mail → on Failure**.
   An e-mail is sent when something breaks (pipeline monitoring).
6. Click **Run now** once to test it.

Every morning the job downloads the **current season** of every league again (newest goals, minutes
and matches), loads any finished season that is still missing, and then refreshes all tables.
**Job keeps running** - it is what keeps the data up to date. When a new season starts,
it is picked up automatically.

#### Job 2: `football_live` (live scores during match days)

1. Create another job: `football_live`.
2. **Task 1:** Notebook `ingest_api_football`, Serverless, parameter `mode` = `live`.
3. **Task 2:** Pipeline `football_scouting`, depends on task 1.
4. **Add trigger → Scheduled → Show cron syntax**, optional
5. **API budget:** live calls use the same daily limit as the history load. On the Pro plan
   (7,500/day) the default `MAX_CALLS_PER_RUN = 6000` leaves plenty for the live job.
   

---

## Step 10 - Create the Streamlit dashboard as a Databricks App

The dashboard runs **inside Databricks** as a [Databricks App](https://docs.databricks.com/en/dev-tools/databricks-apps/).
Databricks hosts it, logs it in with its own **service principal**, and connects it to the
**SQL Warehouse** - no token or a `secrets.toml` file needed.

The files are in the `dashboard` folder of Git folder:

| File / folder | What it does |
|---|---|
| `app.py` | entry point: logo, navigation, sidebar |
| `app.yaml` | tells Databricks to run `streamlit run app.py` and passes the warehouse id |
| `requirements.txt` | Python packages Databricks installs when the app starts |
| `constants.py` | settings, image paths, page list |
| `app_pages/` | one file per page |
| `components/`, `utils/` | shared UI parts and helpers (data loading, formatting, filters) |
| `assets/` | logos + the Home page picture `football_scouting.png` (see `assets/README.md`) |

The whole `dashboard` folder is deployed, so all these files must be in the Git folder.

### 10.1 Create the app

1. Left menu **Compute** → tab **Apps** → **Create app** → **Create a custom app**.
2. Name: `football-scouting` → **Next: Configure**.
3. **App resources** → **Add resource** → **SQL warehouse**:
   - choose the warehouse (Free Edition: "Serverless Starter Warehouse")
   - permission: **Can use**
   - resource key: **`sql-warehouse`** (must match `valueFrom` in `app.yaml`)
4. **Create app**. Wait until the compute shows **Running**.

### 10.2 Give the app access to the gold tables

The app reads data as its **service principal**, so that principal needs read rights.
Open the app → tab **Authorization** (or **Overview**) and copy the **service principal** name / id.
Then run this in a SQL editor or notebook (replace the id):

In **Catalog** → `football_scouting` → **Permissions** → **Grant**, pick the app's service principal.

OR 

```sql
GRANT USE CATALOG ON CATALOG football_scouting TO `<service-principal-application-id>`;
GRANT USE SCHEMA  ON SCHEMA  football_scouting.gold TO `<service-principal-application-id>`;
GRANT SELECT      ON SCHEMA  football_scouting.gold TO `<service-principal-application-id>`;
```


### 10.3 Deploy

1. Open the app → **Deploy**.
2. Source code path: the `dashboard` folder of Git folder, e.g.
   `/Workspace/Users/<your-email>/project_testz_data_bricks/dashboard`
3. **Deploy**. When it says **Running**, click the app **URL** at the top.

After a code change:  in the Git folder, then click **Deploy** again.

With the CLI (optional):

```bash
databricks apps deploy football-scouting --source-code-path /Workspace/Users/<your-email>/project_testz_data_bricks/dashboard
```

---

## Step 11 - Use the dashboard

- **Player Search:** type a name (e.g. Jude or J.Bellingham) and/or use the filters. Displays the player cards
  **with photos** and a results table with photos.
- **View profile:** large photo, season numbers and performance trends over the seasons.
- **Compare Players**, **League Analysis** and **Team Analysis** are in the sidebar.
- Share it: open the app → **Permissions** → give other users **Can use**.

Player photos come from API-Football (`https://media.api-sports.io/football/players/<id>.png`),
stored in `gold.dim_player.photo_url`.

> Free Edition: an app stops automatically after a while without use. Open the app page and click **Start** again.

---
