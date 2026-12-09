"""
seed_fields.py - Extra career fields for the knowledge base.

Each field is one self-contained pack:
  facts   - the yes/no questions a student answers (English, Khmer)
  rules   - which answers lead to which career. The words between "YES to" and "→"
            are matched against the questions, so they must use the same words.
  careers - the career details shown with a recommendation

seed.py installs each pack once. manage.py reads the Khmer text from here.
"""

EXTRA_FIELDS = [
    # ── Engineering ───────────────────────────────────────────────────────────
    {
        "category": "Engineering",
        "category_kh": "វិស្វកម្ម (Engineering)",
        "facts": [
            ("Do you enjoy figuring out how machines and engines work?",
             "តើអ្នកចូលចិត្តស្វែងយល់ពីរបៀបដែលម៉ាស៊ីន និងគ្រឿងយន្តដំណើរការដែរឬទេ?"),
            ("Are you interested in designing buildings, roads, or bridges?",
             "តើអ្នកចាប់អារម្មណ៍លើការរចនាអគារ ផ្លូវ ឬស្ពានដែរឬទេ?"),
            ("Do you enjoy working with electricity, circuits, or electronics?",
             "តើអ្នកចូលចិត្តធ្វើការជាមួយអគ្គិសនី សៀគ្វី ឬគ្រឿងអេឡិចត្រូនិកដែរឬទេ?"),
            ("Do you like using mathematics and physics to solve practical problems?",
             "តើអ្នកចូលចិត្តប្រើគណិតវិទ្យា និងរូបវិទ្យាដើម្បីដោះស្រាយបញ្ហាជាក់ស្តែងដែរឬទេ?"),
            ("Do you enjoy building or repairing things with your hands?",
             "តើអ្នកចូលចិត្តបង្កើត ឬជួសជុលរបស់របរដោយដៃរបស់អ្នកដែរឬទេ?"),
            ("Are you interested in drawing technical plans or 3D models?",
             "តើអ្នកចាប់អារម្មណ៍លើការគូរប្លង់បច្ចេកទេស ឬគំរូ 3D ដែរឬទេ?"),
            ("Would you enjoy supervising work on a construction site?",
             "តើអ្នកចង់ត្រួតពិនិត្យការងារនៅការដ្ឋានសំណង់ដែរឬទេ?"),
        ],
        "rules": [
            ("Civil Engineer", "If user answers YES to designing buildings, roads, bridges, and supervising a construction site → Recommend Civil Engineer"),
            ("Mechanical Engineer", "If user answers YES to machines, engines, and repairing things by hand → Recommend Mechanical Engineer"),
            ("Electrical Engineer", "If user answers YES to electricity, circuits, electronics, and physics → Recommend Electrical Engineer"),
            ("Architect", "If user answers YES to drawing technical plans, 3D models, and designing buildings → Recommend Architect"),
        ],
        "careers": [
            {"title": "Civil Engineer", "kh": "វិស្វករសំណង់ស៊ីវិល (Civil Engineer)", "min_salary": 60000, "max_salary": 110000,
             "description": "Plans, designs, and supervises the construction of roads, bridges, buildings, and water systems.",
             "required_skills": "Structural Analysis, AutoCAD, Project Planning, Surveying, Mathematics",
             "education_requirements": "Bachelor's degree in Civil Engineering."},
            {"title": "Mechanical Engineer", "kh": "វិស្វករមេកានិក (Mechanical Engineer)", "min_salary": 62000, "max_salary": 112000,
             "description": "Designs, tests, and maintains machines, engines, and mechanical systems.",
             "required_skills": "Mechanics, CAD Design, Thermodynamics, Problem Solving, Maintenance",
             "education_requirements": "Bachelor's degree in Mechanical Engineering."},
            {"title": "Electrical Engineer", "kh": "វិស្វករអគ្គិសនី (Electrical Engineer)", "min_salary": 65000, "max_salary": 118000,
             "description": "Designs and maintains electrical systems, power networks, and electronic devices.",
             "required_skills": "Circuit Design, Power Systems, Electronics, Physics, Safety Standards",
             "education_requirements": "Bachelor's degree in Electrical or Electronic Engineering."},
            {"title": "Architect", "kh": "ស្ថាបត្យករ (Architect)", "min_salary": 58000, "max_salary": 115000,
             "description": "Designs buildings and spaces that are safe, practical, and attractive, and prepares their plans.",
             "required_skills": "Architectural Drawing, 3D Modelling, Creativity, Building Codes, Communication",
             "education_requirements": "Bachelor's or Master's degree in Architecture and a professional licence."},
        ],
    },

    # ── Education ─────────────────────────────────────────────────────────────
    {
        "category": "Education",
        "category_kh": "អប់រំ (Education)",
        "facts": [
            ("Do you enjoy explaining ideas so that other people understand them?",
             "តើអ្នកចូលចិត្តពន្យល់គំនិតឱ្យអ្នកដទៃយល់ដែរឬទេ?"),
            ("Are you patient when helping someone who learns slowly?",
             "តើអ្នកមានភាពអត់ធ្មត់ពេលជួយអ្នកដែលរៀនយឺតដែរឬទេ?"),
            ("Do you enjoy working with children or teenagers?",
             "តើអ្នកចូលចិត្តធ្វើការជាមួយកុមារ ឬយុវវ័យដែរឬទេ?"),
            ("Are you interested in how people learn and develop?",
             "តើអ្នកចាប់អារម្មណ៍លើរបៀបដែលមនុស្សរៀនសូត្រ និងអភិវឌ្ឍខ្លួនដែរឬទេ?"),
            ("Would you enjoy preparing lessons and speaking in front of a class?",
             "តើអ្នកចង់រៀបចំមេរៀន និងនិយាយនៅមុខថ្នាក់រៀនដែរឬទេ?"),
            ("Do you like listening to people and giving them advice about their problems?",
             "តើអ្នកចូលចិត្តស្តាប់អ្នកដទៃ និងផ្តល់ដំបូន្មានអំពីបញ្ហារបស់ពួកគេដែរឬទេ?"),
            ("Are you interested in teaching languages such as English or Khmer?",
             "តើអ្នកចាប់អារម្មណ៍លើការបង្រៀនភាសា ដូចជាភាសាអង់គ្លេស ឬភាសាខ្មែរដែរឬទេ?"),
        ],
        "rules": [
            ("Primary School Teacher", "If user answers YES to working with children, preparing lessons, and being patient → Recommend Primary School Teacher"),
            ("High School Teacher", "If user answers YES to explaining ideas, teenagers, and speaking in front of a class → Recommend High School Teacher"),
            ("School Counselor", "If user answers YES to listening, giving advice, and how students develop → Recommend School Counselor"),
            ("Language Teacher", "If user answers YES to teaching languages such as English or Khmer and explaining ideas → Recommend Language Teacher"),
        ],
        "careers": [
            {"title": "Primary School Teacher", "kh": "គ្រូបង្រៀនបឋមសិក្សា (Primary School Teacher)", "min_salary": 40000, "max_salary": 70000,
             "description": "Teaches young children reading, writing, mathematics, and social skills in their first school years.",
             "required_skills": "Patience, Lesson Planning, Classroom Management, Communication, Creativity",
             "education_requirements": "Bachelor's degree in Education or a teacher training certificate."},
            {"title": "High School Teacher", "kh": "គ្រូបង្រៀនវិទ្យាល័យ (High School Teacher)", "min_salary": 45000, "max_salary": 80000,
             "description": "Teaches one or more subjects to teenagers and prepares them for exams and further study.",
             "required_skills": "Subject Knowledge, Public Speaking, Lesson Planning, Assessment, Mentoring",
             "education_requirements": "Bachelor's degree in the teaching subject plus a teaching qualification."},
            {"title": "School Counselor", "kh": "អ្នកប្រឹក្សាយោបល់សាលា (School Counselor)", "min_salary": 45000, "max_salary": 78000,
             "description": "Supports students with study choices, personal problems, and plans for their future.",
             "required_skills": "Active Listening, Empathy, Counselling, Confidentiality, Communication",
             "education_requirements": "Bachelor's or Master's degree in Psychology, Counselling, or Education."},
            {"title": "Language Teacher", "kh": "គ្រូបង្រៀនភាសា (Language Teacher)", "min_salary": 38000, "max_salary": 68000,
             "description": "Teaches a language such as English or Khmer, covering speaking, listening, reading, and writing.",
             "required_skills": "Language Fluency, Grammar, Pronunciation, Lesson Planning, Patience",
             "education_requirements": "Bachelor's degree in the language or in Education; a TESOL certificate for English."},
        ],
    },

    # ── Finance ───────────────────────────────────────────────────────────────
    {
        "category": "Finance",
        "category_kh": "ហិរញ្ញវត្ថុ (Finance)",
        "facts": [
            ("Do you enjoy working with numbers and calculations?",
             "តើអ្នកចូលចិត្តធ្វើការជាមួយលេខ និងការគណនាដែរឬទេ?"),
            ("Are you careful and accurate when checking details?",
             "តើអ្នកមានភាពប្រុងប្រយ័ត្ន និងសុក្រឹតពេលពិនិត្យព័ត៌មានលម្អិតដែរឬទេ?"),
            ("Are you interested in how banks, loans, and interest work?",
             "តើអ្នកចាប់អារម្មណ៍លើរបៀបដែលធនាគារ ប្រាក់កម្ចី និងការប្រាក់ដំណើរការដែរឬទេ?"),
            ("Do you enjoy tracking income, expenses, or budgets?",
             "តើអ្នកចូលចិត្តតាមដានចំណូល ចំណាយ ឬថវិកាដែរឬទេ?"),
            ("Are you interested in investing, stocks, or financial markets?",
             "តើអ្នកចាប់អារម្មណ៍លើការវិនិយោគ ភាគហ៊ុន ឬទីផ្សារហិរញ្ញវត្ថុដែរឬទេ?"),
            ("Would you enjoy preparing financial reports or tax documents?",
             "តើអ្នកចង់រៀបចំរបាយការណ៍ហិរញ្ញវត្ថុ ឬឯកសារពន្ធដារដែរឬទេ?"),
            ("Do you like finding mistakes in records or spreadsheets?",
             "តើអ្នកចូលចិត្តស្វែងរកកំហុសក្នុងបញ្ជី ឬតារាងទិន្នន័យដែរឬទេ?"),
        ],
        "rules": [
            ("Accountant", "If user answers YES to tracking income and expenses, budgets, and preparing reports or tax documents → Recommend Accountant"),
            ("Bank Officer", "If user answers YES to banks, loans, interest, and working with numbers → Recommend Bank Officer"),
            ("Financial Analyst", "If user answers YES to investing, stocks, financial markets, and calculations → Recommend Financial Analyst"),
            ("Auditor", "If user answers YES to checking details accurately and finding mistakes in records or spreadsheets → Recommend Auditor"),
        ],
        "careers": [
            {"title": "Accountant", "kh": "គណនេយ្យករ (Accountant)", "min_salary": 50000, "max_salary": 90000,
             "description": "Records and reports the income, expenses, and taxes of a business or organisation.",
             "required_skills": "Bookkeeping, Excel, Tax Rules, Financial Reporting, Attention to Detail",
             "education_requirements": "Bachelor's degree in Accounting or Finance; ACCA or CPA is an advantage."},
            {"title": "Bank Officer", "kh": "មន្ត្រីធនាគារ (Bank Officer)", "min_salary": 42000, "max_salary": 80000,
             "description": "Serves bank customers, opens accounts, and assesses and manages loans.",
             "required_skills": "Customer Service, Credit Analysis, Numeracy, Banking Products, Honesty",
             "education_requirements": "Bachelor's degree in Banking, Finance, or Business."},
            {"title": "Financial Analyst", "kh": "អ្នកវិភាគហិរញ្ញវត្ថុ (Financial Analyst)", "min_salary": 60000, "max_salary": 115000,
             "description": "Studies financial data and markets to advise on investments and business decisions.",
             "required_skills": "Financial Modelling, Excel, Statistics, Market Research, Reporting",
             "education_requirements": "Bachelor's degree in Finance, Economics, or Accounting; CFA is an advantage."},
            {"title": "Auditor", "kh": "សវនករ (Auditor)", "min_salary": 52000, "max_salary": 98000,
             "description": "Checks financial records to confirm they are accurate and follow the law.",
             "required_skills": "Auditing Standards, Attention to Detail, Accounting, Integrity, Report Writing",
             "education_requirements": "Bachelor's degree in Accounting or Auditing; ACCA or CPA is an advantage."},
        ],
    },

    # ── Law & Public Service ──────────────────────────────────────────────────
    {
        "category": "Law & Public Service",
        "category_kh": "ច្បាប់ និងសេវាសាធារណៈ (Law & Public Service)",
        "facts": [
            ("Do you care strongly about fairness and justice?",
             "តើអ្នកយកចិត្តទុកដាក់ខ្លាំងលើភាពស្មើភាព និងយុត្តិធម៌ដែរឬទេ?"),
            ("Do you enjoy debating and defending your opinion with evidence?",
             "តើអ្នកចូលចិត្តជជែកវែកញែក និងការពារទស្សនៈរបស់អ្នកដោយភស្តុតាងដែរឬទេ?"),
            ("Are you interested in laws, rights, and how courts work?",
             "តើអ្នកចាប់អារម្មណ៍លើច្បាប់ សិទ្ធិ និងរបៀបដែលតុលាការដំណើរការដែរឬទេ?"),
            ("Would you like to protect people and keep your community safe?",
             "តើអ្នកចង់ការពារប្រជាជន និងរក្សាសុវត្ថិភាពសហគមន៍របស់អ្នកដែរឬទេ?"),
            ("Are you interested in government, politics, or public policy?",
             "តើអ្នកចាប់អារម្មណ៍លើរដ្ឋាភិបាល នយោបាយ ឬគោលនយោបាយសាធារណៈដែរឬទេ?"),
            ("Do you enjoy reading long documents carefully to find important details?",
             "តើអ្នកចូលចិត្តអានឯកសារវែងៗដោយយកចិត្តទុកដាក់ ដើម្បីរកចំណុចសំខាន់ៗដែរឬទេ?"),
            ("Would you like to help solve problems in your community or village?",
             "តើអ្នកចង់ជួយដោះស្រាយបញ្ហានៅក្នុងសហគមន៍ ឬភូមិរបស់អ្នកដែរឬទេ?"),
        ],
        "rules": [
            ("Lawyer", "If user answers YES to debating, defending an opinion with evidence, laws, and courts → Recommend Lawyer"),
            ("Police Officer", "If user answers YES to protecting people, keeping the community safe, and justice → Recommend Police Officer"),
            ("Public Administrator", "If user answers YES to government, politics, public policy, and solving village problems → Recommend Public Administrator"),
            ("Legal Assistant", "If user answers YES to reading documents, finding important details, and rights → Recommend Legal Assistant"),
        ],
        "careers": [
            {"title": "Lawyer", "kh": "មេធាវី (Lawyer)", "min_salary": 65000, "max_salary": 140000,
             "description": "Advises clients on the law and represents them in negotiations and in court.",
             "required_skills": "Legal Research, Argumentation, Writing, Negotiation, Ethics",
             "education_requirements": "Bachelor of Laws (LLB) and admission to the Bar Association."},
            {"title": "Police Officer", "kh": "មន្ត្រីនគរបាល (Police Officer)", "min_salary": 38000, "max_salary": 75000,
             "description": "Keeps the public safe, prevents and investigates crime, and enforces the law.",
             "required_skills": "Discipline, Physical Fitness, Observation, Communication, Knowledge of Law",
             "education_requirements": "High school diploma and police academy training; a degree helps promotion."},
            {"title": "Public Administrator", "kh": "មន្ត្រីរដ្ឋបាលសាធារណៈ (Public Administrator)", "min_salary": 42000, "max_salary": 85000,
             "description": "Works in government offices to plan, manage, and deliver public services and policies.",
             "required_skills": "Policy Analysis, Administration, Report Writing, Planning, Public Communication",
             "education_requirements": "Bachelor's degree in Public Administration, Law, or Political Science."},
            {"title": "Legal Assistant", "kh": "ជំនួយការផ្នែកច្បាប់ (Legal Assistant)", "min_salary": 38000, "max_salary": 65000,
             "description": "Supports lawyers by researching cases, preparing documents, and organising files.",
             "required_skills": "Legal Research, Document Drafting, Organisation, Attention to Detail, Confidentiality",
             "education_requirements": "Associate or Bachelor's degree in Law or a paralegal certificate."},
        ],
    },

    # ── Hospitality & Tourism ─────────────────────────────────────────────────
    {
        "category": "Hospitality & Tourism",
        "category_kh": "បដិសណ្ឋារកិច្ច និងទេសចរណ៍ (Hospitality & Tourism)",
        "facts": [
            ("Do you enjoy welcoming and serving guests?",
             "តើអ្នកចូលចិត្តស្វាគមន៍ និងបម្រើភ្ញៀវដែរឬទេ?"),
            ("Are you interested in cooking or creating new dishes?",
             "តើអ្នកចាប់អារម្មណ៍លើការធ្វើម្ហូប ឬបង្កើតមុខម្ហូបថ្មីៗដែរឬទេ?"),
            ("Do you enjoy traveling and learning about other cultures?",
             "តើអ្នកចូលចិត្តធ្វើដំណើរ និងស្វែងយល់ពីវប្បធម៌ផ្សេងៗដែរឬទេ?"),
            ("Would you enjoy guiding visitors around temples and historical sites?",
             "តើអ្នកចង់នាំភ្ញៀវទេសចរទស្សនាប្រាសាទ និងតំបន់ប្រវត្តិសាស្ត្រដែរឬទេ?"),
            ("Do you stay calm and polite when a customer is unhappy?",
             "តើអ្នកនៅតែស្ងប់ស្ងាត់ និងគួរសម ពេលអតិថិជនមិនពេញចិត្តដែរឬទេ?"),
            ("Do you enjoy organizing events, parties, or ceremonies?",
             "តើអ្នកចូលចិត្តរៀបចំព្រឹត្តិការណ៍ ពិធីជប់លៀង ឬពិធីផ្សេងៗដែរឬទេ?"),
            ("Are you comfortable speaking foreign languages with visitors?",
             "តើអ្នកមានទំនុកចិត្តក្នុងការនិយាយភាសាបរទេសជាមួយភ្ញៀវដែរឬទេ?"),
        ],
        "rules": [
            ("Hotel Manager", "If user answers YES to welcoming and serving guests and staying calm with an unhappy customer → Recommend Hotel Manager"),
            ("Chef", "If user answers YES to cooking, creating new dishes, and serving guests → Recommend Chef"),
            ("Tour Guide", "If user answers YES to traveling, cultures, guiding visitors around temples, and foreign languages → Recommend Tour Guide"),
            ("Event Planner", "If user answers YES to organizing events, parties, and ceremonies and staying polite → Recommend Event Planner"),
        ],
        "careers": [
            {"title": "Hotel Manager", "kh": "អ្នកគ្រប់គ្រងសណ្ឋាគារ (Hotel Manager)", "min_salary": 50000, "max_salary": 100000,
             "description": "Runs the daily operations of a hotel, leads the staff, and makes sure guests are satisfied.",
             "required_skills": "Customer Service, Leadership, Budgeting, Problem Solving, Foreign Languages",
             "education_requirements": "Bachelor's degree in Hospitality or Hotel Management."},
            {"title": "Chef", "kh": "ចុងភៅ (Chef)", "min_salary": 38000, "max_salary": 85000,
             "description": "Plans menus, prepares dishes, and manages a professional kitchen.",
             "required_skills": "Cooking Techniques, Food Safety, Creativity, Time Management, Teamwork",
             "education_requirements": "Culinary school certificate or apprenticeship in a professional kitchen."},
            {"title": "Tour Guide", "kh": "មគ្គុទ្ទេសក៍ទេសចរណ៍ (Tour Guide)", "min_salary": 30000, "max_salary": 60000,
             "description": "Leads visitors to temples, historical sites, and attractions and explains their history and culture.",
             "required_skills": "Foreign Languages, History Knowledge, Storytelling, Friendliness, First Aid",
             "education_requirements": "Tourism certificate or degree and an official tour guide licence."},
            {"title": "Event Planner", "kh": "អ្នករៀបចំព្រឹត្តិការណ៍ (Event Planner)", "min_salary": 40000, "max_salary": 78000,
             "description": "Organises weddings, ceremonies, conferences, and parties from budget to the final day.",
             "required_skills": "Organisation, Budgeting, Negotiation, Creativity, Communication",
             "education_requirements": "Bachelor's degree in Hospitality, Marketing, or Event Management."},
        ],
    },

    # ── Agriculture & Environment ─────────────────────────────────────────────
    {
        "category": "Agriculture & Environment",
        "category_kh": "កសិកម្ម និងបរិស្ថាន (Agriculture & Environment)",
        "facts": [
            ("Do you enjoy working outdoors more than in an office?",
             "តើអ្នកចូលចិត្តធ្វើការនៅខាងក្រៅ ជាងនៅក្នុងការិយាល័យដែរឬទេ?"),
            ("Are you interested in growing crops, vegetables, or fruit?",
             "តើអ្នកចាប់អារម្មណ៍លើការដាំដំណាំ បន្លែ ឬផ្លែឈើដែរឬទេ?"),
            ("Do you enjoy caring for animals?",
             "តើអ្នកចូលចិត្តថែទាំសត្វដែរឬទេ?"),
            ("Are you concerned about protecting forests, rivers, and wildlife?",
             "តើអ្នកខ្វល់ខ្វាយអំពីការការពារព្រៃឈើ ទន្លេ និងសត្វព្រៃដែរឬទេ?"),
            ("Are you interested in how weather, soil, and water affect farming?",
             "តើអ្នកចាប់អារម្មណ៍លើរបៀបដែលអាកាសធាតុ ដី និងទឹកជះឥទ្ធិពលដល់កសិកម្មដែរឬទេ?"),
            ("Would you like to help farmers produce more food with modern methods?",
             "តើអ្នកចង់ជួយកសិករផលិតស្បៀងអាហារឱ្យបានច្រើនជាងមុន ដោយវិធីសាស្ត្រទំនើបដែរឬទេ?"),
            ("Are you interested in reducing pollution and waste?",
             "តើអ្នកចាប់អារម្មណ៍លើការកាត់បន្ថយការបំពុល និងកាកសំណល់ដែរឬទេ?"),
        ],
        "rules": [
            ("Agronomist", "If user answers YES to growing crops, soil and water, and helping farmers produce food → Recommend Agronomist"),
            ("Veterinarian", "If user answers YES to caring for animals and working outdoors → Recommend Veterinarian"),
            ("Environmental Officer", "If user answers YES to protecting forests, rivers, wildlife, and reducing pollution and waste → Recommend Environmental Officer"),
        ],
        "careers": [
            {"title": "Agronomist", "kh": "អ្នកជំនាញកសិកម្ម (Agronomist)", "min_salary": 42000, "max_salary": 82000,
             "description": "Advises farmers on soil, seeds, water, and methods that raise crop yields in a sustainable way.",
             "required_skills": "Crop Science, Soil Analysis, Irrigation, Field Research, Communication",
             "education_requirements": "Bachelor's degree in Agronomy or Agricultural Science."},
            {"title": "Veterinarian", "kh": "ពេទ្យសត្វ (Veterinarian)", "min_salary": 60000, "max_salary": 115000,
             "description": "Prevents, diagnoses, and treats illness and injury in pets and farm animals.",
             "required_skills": "Animal Anatomy, Diagnosis, Surgery, Compassion, Communication",
             "education_requirements": "Doctor of Veterinary Medicine (DVM) and a veterinary licence."},
            {"title": "Environmental Officer", "kh": "មន្ត្រីបរិស្ថាន (Environmental Officer)", "min_salary": 45000, "max_salary": 88000,
             "description": "Protects forests, water, and wildlife and helps organisations reduce pollution and waste.",
             "required_skills": "Environmental Science, Field Surveys, Regulations, Data Analysis, Report Writing",
             "education_requirements": "Bachelor's degree in Environmental Science or Natural Resource Management."},
        ],
    },
]


def normalize_question(text):
    """Lookup key for a question: lower case, no trailing punctuation."""
    return (text or '').strip().lower().rstrip('?.,!').strip()


# Khmer text for the questions and categories above, keyed the way manage.py looks them up.
EXTRA_QUESTIONS_KH = {
    normalize_question(en): kh for field in EXTRA_FIELDS for en, kh in field["facts"]
}
EXTRA_CATEGORIES_KH = {
    field["category"].lower(): field["category_kh"] for field in EXTRA_FIELDS
}
