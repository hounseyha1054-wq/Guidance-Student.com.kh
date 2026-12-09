"""
seed_salaries.py - One-time change of career salaries to Cambodian pay levels.

The first salary figures were international (US-style) and far too high for students in
Cambodia. The defaults in seed.py and seed_fields.py now hold Cambodian figures; this table
brings a database that was created earlier up to date.

All figures are US dollars per YEAR (monthly pay x 12), from an entry-level salary to an
experienced one. They are estimates from public salary guides for Cambodia (2026) and
should be reviewed from time to time.

    title: (old minimum, old maximum, new minimum, new maximum)
"""

CAMBODIA_SALARIES = {
    "Software Developer"      : ( 65000, 125000,  4800, 18000),
    "Web Developers"          : ( 50000,  95000,  4200, 14400),
    "Data Analyst"            : ( 55000, 105000,  4800, 15600),
    "Cybersecurity Analyst"   : ( 70000, 130000,  6000, 21600),
    "Marketing Manager"       : ( 55000, 110000,  7200, 21600),
    "Business Analyst"        : ( 60000, 115000,  6000, 18000),
    "Project Manager"         : ( 65000, 120000,  8400, 24000),
    "Sales Manager"           : ( 50000, 105000,  7200, 21600),
    "Graphic Designer"        : ( 45000,  85000,  3600, 10800),
    "Content Writer"          : ( 40000,  80000,  3000,  9600),
    "Video Producer"          : ( 48000,  95000,  3600, 12000),
    "Doctor / Physician"      : (130000, 260000,  9600, 30000),
    "Research Scientist"      : ( 65000, 125000,  4800, 14400),
    "Nurse"                   : ( 55000,  95000,  3600,  8400),
    "Civil Engineer"          : ( 60000, 110000,  4800, 15600),
    "Mechanical Engineer"     : ( 62000, 112000,  4800, 14400),
    "Electrical Engineer"     : ( 65000, 118000,  4800, 15600),
    "Architect"               : ( 58000, 115000,  5400, 18000),
    "Primary School Teacher"  : ( 40000,  70000,  3600,  6000),
    "High School Teacher"     : ( 45000,  80000,  4200,  7800),
    "School Counselor"        : ( 45000,  78000,  3600,  8400),
    "Language Teacher"        : ( 38000,  68000,  3600, 10800),
    "Accountant"              : ( 50000,  90000,  3600, 12000),
    "Bank Officer"            : ( 42000,  80000,  3600, 10800),
    "Financial Analyst"       : ( 60000, 115000,  5400, 16800),
    "Auditor"                 : ( 52000,  98000,  4800, 15600),
    "Lawyer"                  : ( 65000, 140000,  6000, 24000),
    "Police Officer"          : ( 38000,  75000,  3600,  7200),
    "Public Administrator"    : ( 42000,  85000,  3600,  9600),
    "Legal Assistant"         : ( 38000,  65000,  3000,  7200),
    "Hotel Manager"           : ( 50000, 100000,  7200, 24000),
    "Chef"                    : ( 38000,  85000,  3600, 14400),
    "Tour Guide"              : ( 30000,  60000,  3000,  9600),
    "Event Planner"           : ( 40000,  78000,  3600, 10800),
    "Agronomist"              : ( 42000,  82000,  4200, 10800),
    "Veterinarian"            : ( 60000, 115000,  4800, 14400),
    "Environmental Officer"   : ( 45000,  88000,  4200, 10800),
}
