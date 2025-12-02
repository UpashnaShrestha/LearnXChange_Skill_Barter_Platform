"""
Script to add Music skills to the database
Run this with: python manage.py shell < add_music_skills.py
"""

from users.models import Skill

# Music skills to add
music_skills = [
    {"name": "Guitar", "category": "Music", "description": "Learn to play acoustic or electric guitar, including chords, strumming patterns, and fingerpicking techniques."},
    {"name": "Piano", "category": "Music", "description": "Master piano playing, from basic scales and chords to advanced compositions and improvisation."},
    {"name": "Singing", "category": "Music", "description": "Develop vocal techniques, breath control, pitch accuracy, and performance skills."},
    {"name": "Drums", "category": "Music", "description": "Learn drumming fundamentals, rhythm patterns, coordination, and various drumming styles."},
    {"name": "Violin", "category": "Music", "description": "Study violin techniques including bowing, fingering, posture, and musical expression."},
    {"name": "Music Theory", "category": "Music", "description": "Understand the fundamentals of music including notation, scales, harmony, and composition."},
    {"name": "Music Production", "category": "Music", "description": "Learn digital audio workstations (DAWs), mixing, mastering, and electronic music creation."},
    {"name": "DJ Skills", "category": "Music", "description": "Master DJ techniques including beatmatching, mixing, scratching, and music selection."},
    {"name": "Bass Guitar", "category": "Music", "description": "Learn bass guitar fundamentals, groove creation, and rhythm section techniques."},
    {"name": "Ukulele", "category": "Music", "description": "Play the ukulele with proper technique, chords, and strumming patterns."},
]

# Add skills to database
added_count = 0
skipped_count = 0

for skill_data in music_skills:
    skill, created = Skill.objects.get_or_create(
        name=skill_data["name"],
        defaults={
            "category": skill_data["category"],
            "description": skill_data["description"]
        }
    )
    if created:
        print(f"✓ Added: {skill.name}")
        added_count += 1
    else:
        print(f"- Skipped (already exists): {skill.name}")
        skipped_count += 1

print(f"\n{'='*50}")
print(f"Summary: {added_count} skills added, {skipped_count} skipped")
print(f"{'='*50}")
