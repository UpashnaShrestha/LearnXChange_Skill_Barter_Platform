# Quick Start Guide - Fix Database Error

## The Error You're Seeing:
```
no such column: users_userprofile.latitude
```

## Fix It in 3 Steps:

### Step 1: Open Terminal/Command Prompt
Press `Win + R`, type `cmd`, press Enter

### Step 2: Navigate to Project
```bash
cd C:\Users\shaky\Desktop\Skill_barter
```

### Step 3: Run Migration Command
```bash
python manage.py migrate
```

That's it! The database will be updated with the missing columns.

---

## Alternative: Double-Click This File
**`RUN_MIGRATIONS.bat`** (in the project folder)

---

## After Migration:
1. Go back to your browser
2. Press `Ctrl + F5` to refresh
3. The error will be gone!

---

## What This Does:
Adds the missing `latitude` and `longitude` columns to the database that the code is trying to access.
