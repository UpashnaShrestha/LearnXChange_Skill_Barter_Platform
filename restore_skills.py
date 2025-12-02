import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

skills_data = [
    # Music & Arts
    ('Guitar', 'Music & Arts', 'Learn to play guitar'),
    ('Piano', 'Music & Arts', 'Learn to play piano'),
    ('Violin', 'Music & Arts', 'Learn to play violin'),
    ('Drums', 'Music & Arts', 'Learn to play drums'),
    ('Singing', 'Music & Arts', 'Learn vocal techniques'),
    ('Drawing', 'Music & Arts', 'Learn drawing skills'),
    ('Painting', 'Music & Arts', 'Learn painting techniques'),
    ('Photography', 'Music & Arts', 'Learn photography'),
    ('Pottery', 'Music & Arts', 'Learn pottery making'),
    ('Sculpture', 'Music & Arts', 'Learn sculpture'),
    
    # Technology
    ('Python Programming', 'Technology', 'Learn Python programming'),
    ('JavaScript', 'Technology', 'Learn JavaScript'),
    ('Web Development', 'Technology', 'Learn web development'),
    ('Mobile App Development', 'Technology', 'Learn mobile app development'),
    ('Data Science', 'Technology', 'Learn data science'),
    ('Machine Learning', 'Technology', 'Learn machine learning'),
    ('Cybersecurity', 'Technology', 'Learn cybersecurity'),
    ('Database Design', 'Technology', 'Learn database design'),
    ('UI/UX Design', 'Technology', 'Learn UI/UX design'),
    ('DevOps', 'Technology', 'Learn DevOps'),
    
    # Languages
    ('Spanish', 'Languages', 'Learn Spanish'),
    ('French', 'Languages', 'Learn French'),
    ('German', 'Languages', 'Learn German'),
    ('Italian', 'Languages', 'Learn Italian'),
    ('Japanese', 'Languages', 'Learn Japanese'),
    ('Chinese (Mandarin)', 'Languages', 'Learn Chinese'),
    ('Korean', 'Languages', 'Learn Korean'),
    ('Portuguese', 'Languages', 'Learn Portuguese'),
    ('Russian', 'Languages', 'Learn Russian'),
    ('Arabic', 'Languages', 'Learn Arabic'),
    
    # Sports & Fitness
    ('Yoga', 'Sports & Fitness', 'Learn yoga'),
    ('Swimming', 'Sports & Fitness', 'Learn swimming'),
    ('Tennis', 'Sports & Fitness', 'Learn tennis'),
    ('Basketball', 'Sports & Fitness', 'Learn basketball'),
    ('Soccer', 'Sports & Fitness', 'Learn soccer'),
    ('Rock Climbing', 'Sports & Fitness', 'Learn rock climbing'),
    ('Martial Arts', 'Sports & Fitness', 'Learn martial arts'),
    ('Running', 'Sports & Fitness', 'Learn running techniques'),
    ('Weightlifting', 'Sports & Fitness', 'Learn weightlifting'),
    ('Dance', 'Sports & Fitness', 'Learn dance'),
    
    # Cooking & Food
    ('Italian Cooking', 'Cooking & Food', 'Learn Italian cooking'),
    ('Baking', 'Cooking & Food', 'Learn baking'),
    ('Vegetarian Cooking', 'Cooking & Food', 'Learn vegetarian cooking'),
    ('BBQ & Grilling', 'Cooking & Food', 'Learn BBQ and grilling'),
    ('Pastry Making', 'Cooking & Food', 'Learn pastry making'),
    ('Wine Tasting', 'Cooking & Food', 'Learn wine tasting'),
    ('Asian Cuisine', 'Cooking & Food', 'Learn Asian cuisine'),
    ('Bread Making', 'Cooking & Food', 'Learn bread making'),
    ('Cocktail Making', 'Cooking & Food', 'Learn cocktail making'),
    ('Food Photography', 'Cooking & Food', 'Learn food photography'),
    
    # Crafts & DIY
    ('Knitting', 'Crafts & DIY', 'Learn knitting'),
    ('Sewing', 'Crafts & DIY', 'Learn sewing'),
    ('Woodworking', 'Crafts & DIY', 'Learn woodworking'),
    ('Jewelry Making', 'Crafts & DIY', 'Learn jewelry making'),
    ('Gardening', 'Crafts & DIY', 'Learn gardening'),
    ('Home Repair', 'Crafts & DIY', 'Learn home repair'),
    ('Embroidery', 'Crafts & DIY', 'Learn embroidery'),
    ('Candle Making', 'Crafts & DIY', 'Learn candle making'),
    ('Soap Making', 'Crafts & DIY', 'Learn soap making'),
    ('Origami', 'Crafts & DIY', 'Learn origami'),
    
    # Business & Finance
    ('Digital Marketing', 'Business & Finance', 'Learn digital marketing'),
    ('Public Speaking', 'Business & Finance', 'Learn public speaking'),
    ('Project Management', 'Business & Finance', 'Learn project management'),
    ('Accounting', 'Business & Finance', 'Learn accounting'),
    ('Investment Strategy', 'Business & Finance', 'Learn investment strategy'),
    ('Entrepreneurship', 'Business & Finance', 'Learn entrepreneurship'),
    ('Sales Techniques', 'Business & Finance', 'Learn sales techniques'),
    ('Leadership', 'Business & Finance', 'Learn leadership'),
    ('Negotiation', 'Business & Finance', 'Learn negotiation'),
    ('Business Writing', 'Business & Finance', 'Learn business writing'),
    
    # Academic & Learning
    ('Mathematics', 'Academic & Learning', 'Learn mathematics'),
    ('Physics', 'Academic & Learning', 'Learn physics'),
    ('Chemistry', 'Academic & Learning', 'Learn chemistry'),
    ('Biology', 'Academic & Learning', 'Learn biology'),
    ('History', 'Academic & Learning', 'Learn history'),
    ('Literature', 'Academic & Learning', 'Learn literature'),
    ('Philosophy', 'Academic & Learning', 'Learn philosophy'),
    ('Psychology', 'Academic & Learning', 'Learn psychology'),
    ('Economics', 'Academic & Learning', 'Learn economics'),
    ('Writing', 'Academic & Learning', 'Learn writing'),
]

print("Restoring skills to database...")
count = 0

for name, category, description in skills_data:
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO users_skill (name, category, description)
            VALUES (?, ?, ?)
        """, (name, category, description))
        if cursor.rowcount > 0:
            count += 1
    except Exception as e:
        print(f"Error adding {name}: {e}")

conn.commit()
conn.close()

print(f"✅ Restored {count} skills to the database!")
