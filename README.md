# Health and Fitness Club Management System

COMP 3005 (Fall 2026) final project. A command-line app written in Python with a PostgreSQL database. It uses SQL directly (no ORM).

**Demo video:** https://youtu.be/2N02M9gOCzI

## Team

| Name | Work |
|---|---|
| Kishaan Gidda (101333585) | ER diagram, member operations 1-4 |
| Sheethal Thachet (101332602) | DDL and mapping, view and index, trainer operations 5-7, operation 8 |
| Sidharth Sajan (101338800) | App skeleton and login, admin operations 9-12, room conflict trigger |

## How to run

You need Python 3 and PostgreSQL. Run all commands from the project root.

On Windows, if `psql` or `createdb` is not found, add the PostgreSQL `bin` folder to your PATH (for example `C:\Program Files\PostgreSQL\18\bin`).

1. Install the database driver.

   ```
   pip install -r requirements.txt
   ```

2. Create the database.

   ```
   createdb -U postgres fitness_club
   ```

3. Create the tables, then load the sample data.

   ```
   psql -U postgres -d fitness_club -v ON_ERROR_STOP=1 -f sql/DDL.sql -f sql/DML.sql
   ```

4. Copy `app/config.ini.example` to `app/config.ini` and set your PostgreSQL password.

5. Start the app.

   ```
   python app/main.py
   ```

Running step 3 again resets the database to the sample data. Close the app first.

## Sample logins

The password for every sample account is `test123`.

| Role | Email |
|---|---|
| Member | jonsnow@gmail.com |
| Member | jamielannister@gmail.com |
| Member | robstark@gmail.com |
| Member | aryastark@gmail.com |
| Trainer | cole.palmer@gmail.com |
| Trainer | lamine.yamal@gmail.com |
| Trainer | hugo.ekitike@gmail.com |
| Admin | sidsajan@gmail.com |
| Admin | kishaangidda@gmail.com |
| Admin | sheethalthachet@gmail.com |

Option 4 on the first screen registers a new member.

The sample classes and sessions are dated December 2026. Screens that list only upcoming bookings will not show them after those dates.

## Operations

| # | Role | Operation |
|---|---|---|
| 1 | Member | User registration |
| 2 | Member | Profile management and fitness goals |
| 3 | Member | Health history |
| 4 | Member | PT session scheduling |
| 5 | Trainer | Set availability |
| 6 | Trainer | Schedule view |
| 7 | Trainer | Member lookup |
| 8 | Member | Group class registration |
| 9 | Admin | Room booking |
| 10 | Admin | Equipment maintenance |
| 11 | Admin | Class management |
| 12 | Admin | Billing and payment |

## View, trigger and index

All are in `sql/DDL.sql`.

- **View:** `v_trainer_schedule`, used by the trainer schedule view.
- **Trigger:** `check_room_conflict()` stops a room from being double-booked, for both PT sessions and classes.
- **Index:** `idx_pt_trainer_time` on PT sessions by trainer and start time. A second, unique index allows one active goal of each type per member.

## Project layout

```
sql/     DDL.sql (tables, trigger, view, indexes) and DML.sql (sample data)
app/     Application code
docs/    ERD.pdf (ER diagram, mapping, normalization) and test results
```

Key files in `app/`:

| File | Purpose |
|---|---|
| `main.py` | Start point and login |
| `db.py` | Database connection |
| `auth.py` | Password hashing |
| `menus.py` | Shared menu loop |
| `member.py`, `trainer.py`, `admin.py` | Menu for each role |
