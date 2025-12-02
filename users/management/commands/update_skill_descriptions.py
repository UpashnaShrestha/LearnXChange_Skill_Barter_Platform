from django.core.management.base import BaseCommand
from users.models import Skill

# Dictionary of skill descriptions by category
# Categories are organized to be mutually exclusive and skills are assigned to the most relevant category

SKILL_DESCRIPTIONS = {
    # Technical Skills
    'Programming & Development': {
        'Python': 'A high-level, interpreted programming language known for its readability and versatility. Used in web development, data analysis, AI, and automation.',
        'JavaScript': 'A versatile scripting language primarily used for web development to create interactive effects within web browsers.',
        'TypeScript': 'A strongly typed programming language that builds on JavaScript, adding static type definitions.',
        'Java': 'A class-based, object-oriented programming language designed to have as few implementation dependencies as possible.',
        'C++': 'A general-purpose programming language created as an extension of the C programming language.',
        'C#': 'A general-purpose, multi-paradigm programming language encompassing strong typing, lexically scoped and component-oriented programming disciplines.',
        'PHP': 'A popular general-purpose scripting language especially suited to web development.',
        'Swift': 'A powerful and intuitive programming language for iOS, macOS, watchOS, and tvOS.',
        'Kotlin': 'A cross-platform, statically typed, general-purpose programming language with type inference.',
        'Go': 'A statically typed, compiled programming language designed at Google.'
    },

    'Web Development': {
    'HTML/CSS': 'The standard markup language (HTML) and style sheet language (CSS) used for creating web pages and web applications.',
    'React': 'A JavaScript library for building user interfaces, particularly single-page applications.',
    'Angular': 'A TypeScript-based open-source web application framework led by the Angular Team at Google.',
    'Vue.js': 'A progressive framework for building user interfaces, designed to be incrementally adoptable.',
    'Node.js': 'A JavaScript runtime built on Chrome\'s V8 JavaScript engine for building fast and scalable network applications.',
    'Django': 'A high-level Python web framework that encourages rapid development and clean, pragmatic design.',
    'Ruby on Rails': 'A server-side web application framework written in Ruby under the MIT License.',
    'Express.js': 'A minimal and flexible Node.js web application framework that provides a robust set of features for web and mobile applications.',
    'ASP.NET': 'An open-source, server-side web-application framework designed for web development to produce dynamic web pages.',
    'Spring Boot': 'An open source Java-based framework used to create a micro Service.'
},

'Mobile Development': {
    'React Native': 'An open-source UI software framework created by Meta Platforms for building cross-platform applications.',
    'Flutter': 'An open-source UI software development kit created by Google for building natively compiled applications for mobile, web, and desktop from a single codebase.',
    'iOS Development': 'The process of making mobile applications for Apple hardware, including iPhone and iPad.',
    'Android Development': 'The process by which applications are created for devices running the Android operating system.',
    'Xamarin': 'A Microsoft-owned San Francisco-based software company that provides tools for building cross-platform applications using C#.',
    'Ionic': 'A complete open-source SDK for hybrid mobile app development created by Max Lynch, Ben Sperry, and Adam Bradley of Drifty Co. in 2013.'
},

'Data Science & AI': {
    'Data Science': 'A multi-disciplinary field that uses scientific methods, processes, algorithms and systems to extract knowledge and insights from structured and unstructured data.',
    'Machine Learning': 'A field of artificial intelligence that uses statistical techniques to give computer systems the ability to learn from data.',
    'Deep Learning': 'A subset of machine learning that uses neural networks with many layers to model complex patterns in data.',
    'Data Analysis': 'The process of inspecting, cleansing, transforming, and modeling data to discover useful information.',
    'Data Visualization': 'The graphic representation of data to communicate information clearly and efficiently.',
    'Natural Language Processing': 'A subfield of linguistics, computer science, and artificial intelligence concerned with the interactions between computers and human language.',
    'Computer Vision': 'A field of artificial intelligence that trains computers to interpret and understand the visual world.',
    'Big Data': 'Extremely large data sets that may be analyzed computationally to reveal patterns, trends, and associations.',
    'TensorFlow': 'A free and open-source software library for machine learning and artificial intelligence.',
    'PyTorch': 'An open-source machine learning library based on the Torch library, used for applications such as computer vision and natural language processing.'
},

'DevOps & Cloud': {
    'DevOps': 'A set of practices that combines software development and IT operations to shorten the system development life cycle.',
    'AWS': 'Amazon Web Services, a subsidiary of Amazon providing on-demand cloud computing platforms and APIs to individuals, companies, and governments.',
    'Azure': 'Microsoft\'s cloud computing platform for building, testing, deploying, and managing applications and services through Microsoft-managed data centers.',
    'Google Cloud': 'A suite of cloud computing services that runs on the same infrastructure that Google uses internally for its end-user products.',
    'Docker': 'A set of platform as a service products that use OS-level virtualization to deliver software in packages called containers.',
    'Kubernetes': 'An open-source container-orchestration system for automating computer application deployment, scaling, and management.',
    'CI/CD': 'Continuous Integration and Continuous Delivery, a method to frequently deliver apps to customers by introducing automation into the stages of app development.',
    'Terraform': 'An open-source infrastructure as code software tool that provides a consistent CLI workflow to manage hundreds of cloud services.',
    'Ansible': 'An open-source software provisioning, configuration management, and application-deployment tool.',
    'Jenkins': 'An open source automation server that helps automate the parts of software development related to building, testing, and deploying.'
},

'Cybersecurity': {
    'Ethical Hacking': 'The practice of testing a computer system, network or web application to find security vulnerabilities that a malicious hacker could exploit.',
    'Penetration Testing': 'An authorized simulated cyberattack on a computer system, performed to evaluate the security of the system.',
    'Network Security': 'The practice of preventing and protecting against unauthorized intrusion into corporate networks.',
    'Cryptography': 'The practice and study of techniques for secure communication in the presence of adversarial behavior.',
    'Digital Forensics': 'The process of uncovering and interpreting electronic data for use in a court of law.',
    'Security Analysis': 'The process of studying and understanding the security mechanisms of a system to identify security vulnerabilities.',
    'Incident Response': 'An organized approach to addressing and managing the aftermath of a security breach or cyberattack.',
    'Security Auditing': 'A systematic evaluation of the security of a company\'s information system by measuring how well it conforms to a set of established criteria.'
},

# Creative & Design
'Design & Creative': {
    'UI/UX Design': 'Designing user interfaces and experiences for digital products with a focus on usability and user satisfaction.',
    'Graphic Design': 'The art of visual communication using typography, photography, iconography and illustration.',
    'Motion Graphics': 'Pieces of animation or digital footage which create the illusion of motion or rotation.',
    '3D Modeling': 'The process of developing a mathematical representation of any surface of an object in three dimensions.',
    'Illustration': 'A decoration, interpretation or visual explanation of a text, concept or process.',
    'Typography': 'The art and technique of arranging type to make written language legible, readable, and appealing.',
    'Brand Identity': 'The collection of all elements that a company creates to portray the right image of itself to the consumer.',
    'Digital Art': 'An artistic work or practice that uses digital technology as part of the creative or presentation process.',
    'Game Design': 'The art of applying design and aesthetics to create a game for entertainment or for educational, exercise, or experimental purposes.',
    'AR/VR Design': 'Designing user experiences for augmented and virtual reality applications.'
},

'Video & Photography': {
    'Video Editing': 'The process of manipulating and rearranging video shots to create a new work.',
    'Photography': 'The art, application, and practice of creating durable images by recording light.',
    'Cinematography': 'The art of motion-picture photography and filming either electronically by means of an image sensor, or chemically by means of a light-sensitive material such as film stock.',
    'Color Grading': 'The process of improving the appearance of an image for presentation in different environments on different devices.',
    'Drone Photography': 'The capture of still images and video by a remotely-operated or autonomous unmanned aerial vehicle.',
    'Photo Editing': 'The process of altering or enhancing digital or traditional photographic images using different techniques and tools.',
    'Videography': 'The process of capturing moving images on electronic media (e.g., videotape, direct to disk recording, or solid state storage) and even streaming media.'
},

'Music & Audio': {
    'Music Production': 'The process of creating, recording, and manipulating music.',
    'Audio Engineering': 'The science of recording, mixing, and reproducing sound.',
    'Sound Design': 'The art and practice of creating soundtracks for a variety of needs.',
    'Mixing & Mastering': 'The process of combining multiple recorded tracks into a final version of a song and preparing it for distribution.',
    'Podcasting': 'The preparation and distribution of audio files using RSS feeds to the computers of subscribers.',
    'Voice Acting': 'The art of performing voice-overs to present or represent a character in various works including feature films, dubbed foreign language films, animated short films, and video games.'
},

# Business & Professional
'Business & Management': {
    'Project Management': 'The practice of initiating, planning, executing, controlling, and closing work to achieve specific goals.',
    'Business Strategy': 'The art of planning the most effective way of accomplishing a business objective.',
    'Entrepreneurship': 'The activity of setting up a business or businesses, taking on financial risks in the hope of profit.',
    'Leadership': 'The ability of an individual or a group of individuals to influence and guide followers or other members of an organization.',
    'Business Analysis': 'The discipline of identifying business needs and determining solutions to business problems.',
    'Product Management': 'An organizational function that guides every step of a product\'s lifecycle from development to positioning and pricing.',
    'Operations Management': 'The administration of business practices to create the highest level of efficiency possible within an organization.',
    'Supply Chain Management': 'The management of the flow of goods and services and includes all processes that transform raw materials into final products.',
    'Human Resources': 'The division of a business that is charged with finding, screening, recruiting, and training job applicants.'
},

'Marketing & Sales': {
    'Digital Marketing': 'The marketing of products or services using digital technologies on the internet.',
    'Content Marketing': 'A strategic marketing approach focused on creating and distributing valuable, relevant, and consistent content.',
    'Social Media Marketing': 'The use of social media platforms to connect with your audience to build your brand, increase sales, and drive website traffic.',
    'Email Marketing': 'The act of sending a commercial message, typically to a group of people, using email.',
    'SEO': 'Search Engine Optimization - the practice of increasing the quantity and quality of traffic to your website through organic search engine results.',
    'PPC Advertising': 'Pay-per-click - an internet advertising model used to drive traffic to websites, in which an advertiser pays a publisher when the ad is clicked.',
    'Inbound Marketing': 'A business methodology that attracts customers by creating valuable content and experiences tailored to them.',
    'Marketing Analytics': 'The practice of measuring, managing and analyzing marketing performance to maximize its effectiveness and optimize return on investment.',
    'Sales Funnel': 'The buying process that companies lead customers through when purchasing products.'
},

'Finance & Accounting': {
    'Financial Planning': 'The task of determining how a business will afford to achieve its strategic goals and objectives.',
    'Investment Analysis': 'Researching and evaluating securities or industries for portfolio management and investment decisions.',
    'Financial Modeling': 'The process of creating a summary of a company's expenses and earnings in the form of a spreadsheet that can be used to calculate the impact of a future event or decision.',
    'Bookkeeping': 'The recording of financial transactions, and is part of the process of accounting in business.',
    'Taxation': 'The system by which a government takes money from people and spends it on things such as education, health, and defense.',
    'Risk Management': 'The process of identification, analysis, and acceptance or mitigation of uncertainty in investment decisions.',
    'Corporate Finance': 'The division of finance that deals with how corporations deal with funding sources, capital structuring, and investment decisions.',
    'Financial Reporting': 'The process of producing statements that disclose an organization's financial status to management, investors and the government.'
},

# Languages & Communication
'Languages': {
    'English': 'A West Germanic language that is the official language of many countries and widely used in business and technology.',
    'Spanish': 'A Romance language spoken by over 500 million people worldwide.',
    'French': 'A Romance language spoken by about 300 million people worldwide.',
    'Mandarin': 'A group of Sinitic languages spoken across most of northern and southwestern China.',
    'Japanese': 'An East Asian language spoken by about 128 million people, primarily in Japan.',
    'German': 'A West Germanic language mainly spoken in Central Europe.',
    'Italian': 'A Romance language of the Indo-European language family.',
    'Russian': 'An East Slavic language native to the Russians in Eastern Europe.',
    'Arabic': 'A Central Semitic language that first emerged in the 1st to 4th centuries CE.',
    'Portuguese': 'A Romance language originating in the Iberian Peninsula of Europe.',
    'Korean': 'The official language of both South Korea and North Korea.',
    'Hindi': 'An Indo-Aryan language spoken chiefly in India.',
    'Dutch': 'A West Germanic language spoken by about 25 million people as a first language.',
    'Swedish': 'A North Germanic language spoken natively by at least 10 million people.',
    'Turkish': 'A language spoken as a native language by over 80 million people worldwide.'
},

'Communication': {
    'Public Speaking': 'The process or act of performing a speech to a live audience.',
    'Creative Writing': 'Any writing that goes outside the bounds of normal professional, journalistic, academic, or technical forms of literature.',
    'Technical Writing': 'A type of writing where the author is writing about a particular subject that requires direction, instruction, or explanation.',
    'Copywriting': 'The act or occupation of writing text for the purpose of advertising or other forms of marketing.',
    'Grant Writing': 'The practice of completing an application process for a financial grant provided by an institution such as a government department, corporation, foundation, or trust.',
    'Business Writing': 'A type of writing that is used in a professional setting and is written to provide relevant information to the reader in a clear, concise, and effective manner.',
    'Academic Writing': 'A formal style of writing used in universities and scholarly publications.',
    'Content Writing': 'The process of planning, writing and editing web content, typically for digital marketing purposes.'
},

# Arts & Crafts
'Performing Arts': {
    'Acting': 'An activity in which a story is told by means of its enactment by an actor or actress.',
    'Dance': 'A performing art form consisting of sequences of movement that may be improvised or planned.',
    'Theater': 'A collaborative form of performing art that uses live performers to present the experience of a real or imagined event before a live audience.',
    'Stand-up Comedy': 'A comedic performance to a live audience, usually spoken directly to them.',
    'Magic & Illusion': 'A performing art in which audiences are entertained by staged tricks or illusions of seemingly impossible feats using natural means.',
    'Puppetry': 'A form of theatre or performance that involves the manipulation of puppets – inanimate objects, often resembling some type of human or animal figure.'
},

'Visual Arts': {
    'Painting': 'The practice of applying paint, pigment, color or other medium to a solid surface.',
    'Drawing': 'A form of visual art in which a person uses various drawing instruments to mark paper or another two-dimensional medium.',
    'Sculpture': 'The branch of the visual arts that operates in three dimensions.',
    'Printmaking': 'The process of creating artworks by printing, normally on paper, but also on fabric, wood, metal, and other surfaces.',
    'Ceramics': 'The art of making objects from clay and other ceramic materials that are fired to high temperatures in a kiln.',
    'Textile Arts': 'Arts and crafts that use plant, animal, or synthetic fibers to construct practical or decorative objects.'
},

'Crafts & DIY': {
    'Woodworking': 'The activity or skill of making items from wood, and includes cabinet making, wood carving, joinery, carpentry, and woodturning.',
    'Knitting': 'A method by which yarn is manipulated to create a textile or fabric; it is used in many types of garments.',
    'Sewing': 'The craft of fastening or attaching objects using stitches made with a needle and thread.',
    'Jewelry Making': 'The art or craft of creating jewelry, from design to finished piece.',
    'Pottery': 'The process and the products of forming vessels and other objects with clay and other ceramic materials.',
    'Candle Making': 'The process of making candles from wax, wicks, and other materials.',
    'Soap Making': 'The process of making soap by combining fats or oils with an alkali, such as lye.',
    'Leather Crafting': 'The practice of making leather into craft objects or works of art.',
    'Metalworking': 'The process of shaping and reshaping metals to create useful objects, parts, assemblies, and large scale structures.',
    'Glass Blowing': 'A glassforming technique that involves inflating molten glass into a bubble with the aid of a blowpipe.'
},

# Lifestyle & Wellness
'Health & Fitness': {
    'Yoga': 'A group of physical, mental, and spiritual practices originating in ancient India.',
    'Pilates': 'A form of low-impact exercise that emphasizes proper postural alignment, core strength and muscle balance.',
    'Weight Training': 'A common type of strength training for developing the strength and size of skeletal muscles.',
    'Nutrition': 'The science that interprets the nutrients and other substances in food in relation to maintenance, growth, reproduction, health and disease.',
    'Meditation': 'A practice where an individual uses a technique to train attention and awareness.',
    'Personal Training': 'One-on-one physical fitness training and instruction.',
    'Martial Arts': 'Various sports or skills, mainly of East Asian origin, that began as forms of self-defense or attack.',
    'Dance Fitness': 'A form of exercise that combines dance movements with fitness elements.',
    'Physical Therapy': 'A healthcare profession that improves quality of life through prescribed exercise and patient education.',
    'Massage Therapy': 'The manual manipulation of soft body tissues to enhance health and well-being.'
},

'Culinary Arts': {
    'Cooking': 'The art, science, and craft of preparing food for consumption.',
    'Baking': 'A method of cooking food that uses prolonged dry heat, normally in an oven.',
    'Pastry Arts': 'The art of making pastries, desserts, breads and other baked goods.',
    'Mixology': 'The art and science of mixing drinks, particularly cocktails.',
    'Wine Tasting': 'The sensory examination and evaluation of wine.',
    'Food Styling': 'The art of arranging food to be photographed or filmed.',
    'Food Photography': 'The art of creating still life photographs of food that is both beautiful and appetizing.',
    'Molecular Gastronomy': 'A subdiscipline of food science that seeks to investigate the physical and chemical transformations of ingredients that occur in cooking.',
    'Vegan Cooking': 'The preparation of food using ingredients derived from plants, without animal products.',
    'International Cuisine': 'The preparation of foods from various countries and regions around the world.'
},

'Personal Development': {
    'Time Management': 'The process of organizing and planning how to divide your time between specific activities.',
    'Productivity': 'The effectiveness of productive effort, especially in industry, as measured in terms of the rate of output per unit of input.',
    'Mindfulness': 'The basic human ability to be fully present, aware of where we are and what we\'re doing, and not overly reactive or overwhelmed by what\'s going on around us.',
    'Emotional Intelligence': 'The capability of individuals to recognize their own emotions and those of others, discern between different feelings and label them appropriately.',
    'Critical Thinking': 'The objective analysis of facts to form a judgment.',
    'Problem Solving': 'The process of finding solutions to difficult or complex issues.',
    'Decision Making': 'The cognitive process resulting in the selection of a belief or a course of action among several possible alternative options.',
    'Goal Setting': 'The process of deciding what you want to accomplish and devising a plan to achieve the result you desire.'
},

# Academic & Education
'Academic Subjects': {
    'Mathematics': 'The abstract science of number, quantity, and space.',
    'Physics': 'The natural science that studies matter, its motion and behavior through space and time.',
    'Chemistry': 'The scientific discipline involved with elements and compounds composed of atoms, molecules and ions.',
    'Biology': 'The natural science that studies life and living organisms.',
    'Computer Science': 'The study of computers and computing concepts including software, hardware, and algorithms.',
    'Engineering': 'The use of scientific principles to design and build machines, structures, and other items.',
    'Psychology': 'The scientific study of the human mind and its functions, especially those affecting behavior in a given context.',
    'Philosophy': 'The study of general and fundamental questions about existence, knowledge, values, reason, mind, and ethics.',
    'Economics': 'The social science that studies how people interact with value; in particular, the production, distribution, and consumption of goods and services.',
    'Literature': 'Any collection of written work, but it is also used more narrowly for writings specifically considered to be an art form.'
},

'Teaching & Education': {
    'Curriculum Development': 'The process of planning, implementing, and evaluating curriculum that leads to the achievement of educational goals.',
    'Educational Technology': 'The combined use of computer hardware, software, and educational theory and practice to facilitate learning.',
    'Special Education': 'The practice of educating students in a way that provides accommodations that address their individual differences, disabilities, and special needs.',
    'ESL Teaching': 'Teaching English to non-native speakers of English, typically in a country where English is not the primary language.',
    'Early Childhood Education': 'A branch of education theory that relates to the teaching of children from birth up to the age of eight.',
    'Adult Education': 'A practice in which adults engage in systematic and sustained self-educating activities in order to gain new forms of knowledge, skills, attitudes, or values.',
    'E-Learning': 'Learning conducted via electronic media, typically on the Internet.',
    'Instructional Design': 'The practice of systematically designing, developing and delivering instructional products and experiences, both digital and physical, in a consistent and reliable fashion toward an efficient, effective, appealing, engaging and inspiring acquisition of knowledge.'
},

'Research & Analysis': {
    'Academic Research': 'A process of collecting, analyzing and interpreting information to answer questions or solve problems.',
    'Market Research': 'The process of determining the viability of a new service or product through research conducted directly with potential customers.',
    'Data Analysis': 'The process of inspecting, cleansing, transforming, and modeling data to discover useful information.',
    'Statistical Analysis': 'The science of collecting, exploring and presenting large amounts of data to discover underlying patterns and trends.',
    'Qualitative Research': 'A scientific method of observation to gather non-numerical data, such as text, video, photographs or audio recordings.',
    'Quantitative Research': 'A research strategy that focuses on quantifying the collection and analysis of data.',
    'Case Study Research': 'A research method that involves an in-depth, detailed examination of a particular case within a real-world context.'
},

# Sports & Recreation
'Individual Sports': {
    'Tennis': 'A game in which two or four players strike a ball with rackets over a net stretched across a court.',
    'Golf': 'A club-and-ball sport in which players use various clubs to hit balls into a series of holes on a course in as few strokes as possible.',
    'Swimming': 'The sport or activity of propelling oneself through water using the limbs.',
    'Athletics (Track & Field)': 'A collection of sporting events that involve competitive running, jumping, throwing, and walking.',
    'Gymnastics': 'A sport that includes physical exercises requiring balance, strength, flexibility, agility, coordination, and endurance.',
    'Martial Arts': 'Various sports or skills, mainly of East Asian origin, that began as forms of self-defense or attack.',
    'Cycling': 'The use of bicycles for transport, recreation, exercise or sport.',
    'Running': 'A method of terrestrial locomotion allowing humans to move rapidly on foot.'
},

'Team Sports': {
    'Soccer': 'A game played by two teams of eleven players with a spherical ball that may not be handled during play except by the goalkeepers.',
    'Basketball': 'A game played between two teams of five players in which goals are scored by throwing a ball through a netted hoop.',
    'Volleyball': 'A team sport in which two teams of six players are separated by a net.',
    'Baseball': 'A bat-and-ball game played between two opposing teams who take turns batting and fielding.',
    'American Football': 'A team sport played by two teams of eleven players on a rectangular field with goalposts at each end.',
    'Cricket': 'A bat-and-ball game played between two teams of eleven players on a field at the centre of which is a 22-yard (20-metre) pitch with a wicket at each end.',
    'Hockey': 'A sport in which two teams play against each other by trying to maneuver a ball or a puck into the opponent\'s goal using a hockey stick.',
    'Rugby': 'A contact team sport that originated in England in the first half of the 19th century.'
},

'Outdoor & Adventure': {
    'Hiking': 'A long, vigorous walk, usually on trails or footpaths in the countryside.',
    'Rock Climbing': 'The sport or activity of climbing rock faces, especially with the aid of ropes and special equipment.',
    'Camping': 'An outdoor activity involving overnight stays away from home in a shelter, such as a tent or a recreational vehicle.',
    'Fishing': 'The activity of trying to catch fish, either for sport or for food.',
    'Surfing': 'A surface water sport in which an individual, a surfer, uses a board to ride on the forward section, or face, of a moving wave of water.',
    'Skiing/Snowboarding': 'A winter sport that involves descending a snow-covered slope on skis or a snowboard.',
    'Scuba Diving': 'A mode of underwater diving where the diver uses a self-contained underwater breathing apparatus (scuba) to breathe underwater.',
    'Mountain Biking': 'The sport of riding bicycles off-road, often over rough terrain, using specially designed mountain bikes.'
},

'Mind Sports': {
    'Chess': 'A two-player strategy board game played on a checkered board with 64 squares arranged in an 8×8 grid.',
    'Poker': 'A family of card games that combines gambling, strategy, and skill.',
    'Bridge': 'A trick-taking card game using a standard 52-card deck played by four players in two competing partnerships.',
    'Go': 'An abstract strategy board game for two players in which the aim is to surround more territory than the opponent.',
    'Backgammon': 'One of the oldest known board games, a two-player game of strategy and chance.',
    'Mahjong': 'A tile-based game that was developed in China during the Qing dynasty and has spread throughout the world since the early 20th century.'
}

}

class Command(BaseCommand):
    help = 'Update skill descriptions from a predefined dictionary'

    def handle(self, *args, **options):
        updated_count = 0
        created_count = 0
        
        # Update or create skills
        for category, skills in SKILL_DESCRIPTIONS.items():
            for skill_name, description in skills.items():
                skill, created = Skill.objects.update_or_create(
                    name=skill_name,
                    defaults={
                        'category': category,
                        'description': description
                    }
                )
                
                if created:
                    created_count += 1
                    self.stdout.write(self.style.SUCCESS(f'Created: {skill_name}'))
                else:
                    updated_count += 1
                    self.stdout.write(self.style.SUCCESS(f'Updated: {skill_name}'))
        
        # List skills that weren't updated
        all_defined_skills = set()
        for skills in SKILL_DESCRIPTIONS.values():
            all_defined_skills.update(skills.keys())
            
        existing_skills = set(Skill.objects.values_list('name', flat=True))
        missing_skills = existing_skills - all_defined_skills
        
        if missing_skills:
            self.stdout.write(self.style.WARNING('\nSkills not updated (not in description list):'))
            for skill in sorted(missing_skills):
                self.stdout.write(f'- {skill}')
        
        self.stdout.write(self.style.SUCCESS(f'\nOperation completed!\nCreated: {created_count} skills\nUpdated: {updated_count} skills'))
