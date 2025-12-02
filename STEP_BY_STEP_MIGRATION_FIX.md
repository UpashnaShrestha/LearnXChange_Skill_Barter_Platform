# Step-by-Step Migration Fix Guide

## Problem
You have 2 unapplied migrations with duplicate migration files causing conflicts.

## Solution - Follow These Steps Exactly

### Step 1: Stop the Server
Press `CTRL+C` in the terminal running the server.

### Step 2: Delete Duplicate Files Manually
Navigate to: `c:\Users\shaky\Desktop\Skill_barter\users\migrations\`

Delete these 3 files:
1. `0005_skillrequest.py`
2. `0006_skillrequest.py`
3. `0007_merge_0005_skillrequest_0006_skillrequest.py`

**Keep these files:**
- `0001_initial.py`
- `0002_rename_requester_to_sender.py`
- `0004_alter_userprofile_profile_picture.py`
- `0005_rename_requester_match_sender_userprofile_latitude_and_more.py`
- `__init__.py`

### Step 3: Run Migration Command
Open terminal in `c:\Users\shaky\Desktop\Skill_barter\` and run:
```bash
python manage.py migrate
```

### Step 4: Start Server
```bash
python manage.py runserver
```

## Expected Result
Server should start with:
```
System check identified no issues (0 silenced).
Django version 5.0.6, using settings 'skill_barter.settings'
Starting development server at http://127.0.0.1:8000/
```

No migration warnings!

## If You Still See Errors
Run this command to see migration status:
```bash
python manage.py showmigrations users
```

Then share the output with me.
