from django.core.management.base import BaseCommand
from users.models import Skill


class Command(BaseCommand):
    help = 'Populate the database with sample skills'

    def handle(self, *args, **options):
        skills_data = [
            # Music & Arts
            ('Guitar', 'Music & Arts'),
            ('Piano', 'Music & Arts'),
            ('Violin', 'Music & Arts'),
            ('Drums', 'Music & Arts'),
            ('Singing', 'Music & Arts'),
            ('Drawing', 'Music & Arts'),
            ('Painting', 'Music & Arts'),
            ('Photography', 'Music & Arts'),
            ('Pottery', 'Music & Arts'),
            ('Sculpture', 'Music & Arts'),
            
            # Technology
            ('Python Programming', 'Technology'),
            ('JavaScript', 'Technology'),
            ('Web Development', 'Technology'),
            ('Mobile App Development', 'Technology'),
            ('Data Science', 'Technology'),
            ('Machine Learning', 'Technology'),
            ('Cybersecurity', 'Technology'),
            ('Database Design', 'Technology'),
            ('UI/UX Design', 'Technology'),
            ('DevOps', 'Technology'),
            
            # Languages
            ('Spanish', 'Languages'),
            ('French', 'Languages'),
            ('German', 'Languages'),
            ('Italian', 'Languages'),
            ('Japanese', 'Languages'),
            ('Chinese (Mandarin)', 'Languages'),
            ('Korean', 'Languages'),
            ('Portuguese', 'Languages'),
            ('Russian', 'Languages'),
            ('Arabic', 'Languages'),
            
            # Sports & Fitness
            ('Yoga', 'Sports & Fitness'),
            ('Swimming', 'Sports & Fitness'),
            ('Tennis', 'Sports & Fitness'),
            ('Basketball', 'Sports & Fitness'),
            ('Soccer', 'Sports & Fitness'),
            ('Rock Climbing', 'Sports & Fitness'),
            ('Martial Arts', 'Sports & Fitness'),
            ('Running', 'Sports & Fitness'),
            ('Weightlifting', 'Sports & Fitness'),
            ('Dance', 'Sports & Fitness'),
            
            # Cooking & Food
            ('Italian Cooking', 'Cooking & Food'),
            ('Baking', 'Cooking & Food'),
            ('Vegetarian Cooking', 'Cooking & Food'),
            ('BBQ & Grilling', 'Cooking & Food'),
            ('Pastry Making', 'Cooking & Food'),
            ('Wine Tasting', 'Cooking & Food'),
            ('Asian Cuisine', 'Cooking & Food'),
            ('Bread Making', 'Cooking & Food'),
            ('Cocktail Making', 'Cooking & Food'),
            ('Food Photography', 'Cooking & Food'),
            
            # Crafts & DIY
            ('Knitting', 'Crafts & DIY'),
            ('Sewing', 'Crafts & DIY'),
            ('Woodworking', 'Crafts & DIY'),
            ('Jewelry Making', 'Crafts & DIY'),
            ('Gardening', 'Crafts & DIY'),
            ('Home Repair', 'Crafts & DIY'),
            ('Embroidery', 'Crafts & DIY'),
            ('Candle Making', 'Crafts & DIY'),
            ('Soap Making', 'Crafts & DIY'),
            ('Origami', 'Crafts & DIY'),
            
            # Business & Finance
            ('Digital Marketing', 'Business & Finance'),
            ('Public Speaking', 'Business & Finance'),
            ('Project Management', 'Business & Finance'),
            ('Accounting', 'Business & Finance'),
            ('Investment Strategy', 'Business & Finance'),
            ('Entrepreneurship', 'Business & Finance'),
            ('Sales Techniques', 'Business & Finance'),
            ('Leadership', 'Business & Finance'),
            ('Negotiation', 'Business & Finance'),
            ('Business Writing', 'Business & Finance'),
            
            # Academic & Learning
            ('Mathematics', 'Academic & Learning'),
            ('Physics', 'Academic & Learning'),
            ('Chemistry', 'Academic & Learning'),
            ('Biology', 'Academic & Learning'),
            ('History', 'Academic & Learning'),
            ('Literature', 'Academic & Learning'),
            ('Philosophy', 'Academic & Learning'),
            ('Psychology', 'Academic & Learning'),
            ('Economics', 'Academic & Learning'),
            ('Writing', 'Academic & Learning'),
        ]

        created_count = 0
        for skill_name, category in skills_data:
            skill, created = Skill.objects.get_or_create(
                name=skill_name,
                defaults={'category': category}
            )
            if created:
                created_count += 1
                self.stdout.write(f'Created skill: {skill_name}')

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} skills')
        )
