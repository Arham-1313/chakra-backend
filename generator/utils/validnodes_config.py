"""
Valid parent nodes within each of the special nodes
"""
from generator.utils.specialnodes_config import *

INSTITUTE_CHILDREN = (
    'About the Institute',
)

ADMISSIONS_CHILDREN = (
    'UG Admissions', 'PG Admissions', 'PHD Admissions'
)

ADMINISTRATION_CHILDREN = (
    'Overview',
    'Administrative Positions',
    'Organization'
    'Job Openings',
    'Deans Structure',
    'Resources',

)
ACADEMICS_CHILDREN = (
    'About',
    'Noticeboard',
    'Calendar',
    'Course Structure',
    'Fee Structure',
    'Programme List',
    'Quick Downloads',
    'Centres',
    'Resources for all',
)

CAMPUS_LIFE_CHILDREN = (
    'Overview',
    'Hostel Life',
    'Guest House',
    'Student Groups',
    'Clubs',
    'Sports',
    'Student Governance',
    'Student Festivals',
    'Facilities',
    'Health and well being',
    'Freshers’ FAQ',
    'Map and Telephone Directory',

)
DEPARTMENTS_CHILDREN = (
    'About Us',
    'Announcements',
    'Academics',
    'People',
    'Activities',
    'Highlights',
    'Research',
    'Placement Stats',
    'Miscellaneous',
)
RESEARCH_CHILDREN = (
    'Departmental Research',
    'Industrial Research',
)
CAREERS_CHILDREN = (
    'Intern@IITR',
    'Faculty Positions',
    'Other job openings',
    'Recruitment Exam Archives',
    'FAQs',
)
PLACEMENTS_CHILDREN = (
    'Overview',
    'Why recruit?',
    'Placement Anaylsis',
    'FAQs',
    'Contact Us',
)
RESOURCES_CHILDREN = (
    'Administrative',
    'Academic',
    'Funds Transfer',
    'Initiatives and Foundations',
    'Internal Committees',
    'Miscellaneous',
    'Library',
    'Healthcare',
    'Services and Support',
    'Budding startups from IITR',
    'For alumni',
)

VALID_CHILDREN = {
    INSTITUTE: INSTITUTE_CHILDREN,
    ADMISSIONS: ADMISSIONS_CHILDREN,
    ADMINISTRATION: ADMINISTRATION_CHILDREN,
    ACADEMICS:   ACADEMICS_CHILDREN,
    CAMPUS_LIFE: CAMPUS_LIFE_CHILDREN,
    DEPARTMENTS: DEPARTMENTS_CHILDREN,
    RESEARCH:    RESEARCH_CHILDREN,
    CAREERS:     CAREERS_CHILDREN,
    PLACEMENTS:  PLACEMENTS_CHILDREN,
    RESOURCES:   RESOURCES_CHILDREN
}
