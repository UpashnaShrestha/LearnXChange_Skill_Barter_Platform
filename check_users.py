import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

print("=== Checking Users ===")
print(f"Database: {os.path.abspath('db.sqlite3')}")
print("\nSuperusers:")
superusers = User.objects.filter(is_superuser=True)
if superusers.exists():
    for user in superusers:
        print(f"- {user.username} ({user.email})")
else:
    print("No superusers found.")

print("\nAll users:")
users = User.objects.all()
if users.exists():
    for user in users:
        print(f"- {user.username} ({user.email}) - {'Superuser' if user.is_superuser else 'Regular user'}")
else:
    print("No users found in the database.")
