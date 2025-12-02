"""
Script to fix all template files to use profile_picture.url instead of profile_picture
"""
import os
import re

# Define the template directory
template_dir = r'c:\Users\shaky\Desktop\Skill_barter\templates\users'

# Files to fix
files_to_fix = [
    'user_detail.html',
    'users_by_category.html',
    'my_matches.html',
    'messages.html',
    'explore.html',
    'conversation_detail.html',
    'all_users.html'
]

# Pattern to find profile_picture without .url
patterns = [
    (r'{{ profile\.profile_picture }}', '{{ profile.profile_picture.url }}'),
    (r'{{ match\.profile\.profile_picture }}', '{{ match.profile.profile_picture.url }}'),
    (r'{{ match\.sender\.userprofile\.profile_picture }}', '{{ match.sender.userprofile.profile_picture.url }}'),
    (r'{{ match\.receiver\.userprofile\.profile_picture }}', '{{ match.receiver.userprofile.profile_picture.url }}'),
    (r'{{ user_data\.user\.userprofile\.profile_picture }}', '{{ user_data.user.userprofile.profile_picture.url }}'),
    (r'{{ user_data\.profile\.profile_picture }}', '{{ user_data.profile.profile_picture.url }}'),
    (r'{{ other_user\.userprofile\.profile_picture }}', '{{ other_user.userprofile.profile_picture.url }}'),
]

for filename in files_to_fix:
    filepath = os.path.join(template_dir, filename)
    
    if not os.path.exists(filepath):
        print(f"Skipping {filename} - file not found")
        continue
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Apply all pattern replacements
        for pattern, replacement in patterns:
            content = re.sub(pattern, replacement, content)
        
        # Only write if changes were made
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ Fixed {filename}")
        else:
            print(f"- No changes needed for {filename}")
            
    except Exception as e:
        print(f"✗ Error processing {filename}: {e}")

print("\nTemplate fix complete!")
