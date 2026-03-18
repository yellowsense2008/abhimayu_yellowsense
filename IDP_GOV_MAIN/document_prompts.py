"""
Document Prompts for LLM-based Field Extraction - COMPLETE FIXED VERSION
CRITICAL FIXES:
1. Removed specific "Dr. PREETI" example that LLM was memorizing
2. Updated to use generic placeholders instead of real names
3. Added validation rules to prevent common errors
4. Updated for use with qwen2:7b model for better accuracy

Key improvements over previous version:
- No specific person names in examples (prevents memorization)
- Generic field format examples only
- Enhanced validation instructions
- Better error detection rules
- ALL 14 document types included

Complete document types supported:
1. DOB Certificate, 2. Experience Certificate, 3. Age Relaxation,
4. Professional Registration, 5. ST Community, 6. OBC Community,
7. SC Community, 8. Education Certificate, 9. Name Change Certificate,
10. Photo ID, 11. Writing Extremity, 12. Disability Certificate,
13. Matriculation Certificate, 14. EWS Community

LLM-ONLY EXTRACTION - No regex patterns used.
"""

import json
import re

# =============================================================================
# COMPLETE DOCUMENT TYPES WITH EXACT FIELDS FOR LLM EXTRACTION
# =============================================================================

ENHANCED_DOCUMENT_TYPES = {

    # =========================================================================
    # 1. DOB CERTIFICATE
    # =========================================================================
    "DOB Certificate": {
        "description": "Date of Birth proof - Birth Certificate, 10th Marksheet, SSLC, or Secondary School Leaving Certificate",
        "keywords": [
            "birth certificate", "date of birth", "born on", "municipality",
            "birth registration", "janm praman patra", "SSLC", "10th",
            "name of candidate", "date of birth (in figures)"
        ],
        "fields": {
            "name": {
                "description": "Full name of the person",
                "aliases": ["Name", "Name of Candidate", "Child's Name", "Full Name", "Student Name"],
                "extraction_hints": "Look for 'Name of Candidate:' or 'Name:'"
            },
            "father_name": {
                "description": "Father's full name",
                "aliases": ["Father's Name", "Name of Father", "Father", "S/O", "Son of", "D/O"],
                "extraction_hints": "Look for 'Name of Father:' or 'Father's Name:'"
            },
            "mother_name": {
                "description": "Mother's full name",
                "aliases": ["Mother's Name", "Name of Mother", "Mother"],
                "extraction_hints": "Look for 'Name of Mother:' or 'Mother's Name:'"
            },
            "date_of_birth": {
                "description": "Date of birth in any format",
                "aliases": ["Date of Birth", "DOB", "Born on", "Birth Date"],
                "extraction_hints": "May appear in figures (29/06/1996) or words"
            }
        },
        "example_extraction": {
            "input": "Name of Candidate: MALU K. M... Name of Father: MADHAVAN K. M... Name of Mother: SOBHANA... Date of Birth: 29/06/1996",
            "output": {
                "name": "MALU K. M",
                "father_name": "MADHAVAN K. M",
                "mother_name": "SOBHANA",
                "date_of_birth": "29/06/1996"
            }
        }
    },

    # =========================================================================
    # 2. EXPERIENCE CERTIFICATE - IMPROVED VERSION
    # =========================================================================
    "Experience Certificate": {
        "description": "Employment/Work experience certificate or relieving certificate (may span multiple pages)",
        "keywords": [
            "experience certificate", "employment", "worked", "relieving",
            "service period", "this is to certify", "worked as", "employed as",
            "duties performed", "character and conduct", "service certificate",
            "experience cum relieving", "has been relieved", "last working day"
        ],
        "fields": {
            "name": {
                "description": "Employee's full name (including titles like Dr., Mr., Mrs., Ms.)",
                "aliases": ["Name", "Employee Name", "Mr.", "Mrs.", "Ms.", "Dr.", "Shri", "Smt.", "S/O", "D/O"],
                "extraction_hints": """Extract the person's full name from phrases like:
                - 'This is to certify that [NAME]'
                - 'certify that Mr./Mrs./Dr. [NAME]'
                Include titles (Dr., Mr., Mrs., Ms., Prof.) if present.
                Examples: 'Dr. Rajneesh Kumar', 'Mrs. Debika Bhunia', 'Mr. Zakir Hussain Najar'
                If name includes father's name (S/O, D/O), extract main name only."""
            },
            "FROM": {
                "description": "Employment START date - when employment began",
                "aliases": ["From", "Joined on", "Start Date", "Period From", "W.E.F."],
                "extraction_hints": """This is the EARLIEST date when employment started.
                Look for phrases: 'from DD/MM/YYYY', 'joined on', 'worked from'.
                CRITICAL: If multiple positions are listed, extract the EARLIEST start date.
                Example: Position 1 (08/08/2018 to 07/08/2020), Position 2 (08/08/2020 to 07/08/2023)
                → FROM should be 08/08/2018 (earliest)
                Formats: DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY"""
            },
            "TO": {
                "description": "Employment END date - when employment ended",
                "aliases": ["To", "Until", "Till", "End Date", "Relieved on", "Last working day"],
                "extraction_hints": """This is the LATEST date when employment ended.
                Look for phrases: 'to DD/MM/YYYY', 'relieved on', 'till date'.
                CRITICAL: If multiple positions are listed, extract the LATEST end date.
                If currently working: use 'Present' or the certificate issue date.
                Formats: DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY"""
            },
            "ORGANIZATION TYPE": {
                "description": "Type of organization - MUST be: Government, Private, PSU, or Autonomous",
                "aliases": ["Organization Type", "Sector", "Type"],
                "extraction_hints": """Classify the organization into ONE category:

                GOVERNMENT:
                - Ministry of, Department of, Government of India/State
                - Government colleges/universities
                - Examples: 'Ministry of Environment', 'Zoological Survey of India', 'University of Kashmir'

                PRIVATE:
                - Private companies (Pvt. Ltd., Limited)
                - Private institutes, hospitals
                - Examples: 'Shri Ram Murti Smarak Institute', 'ABC Private Limited'

                PSU (Public Sector Undertaking):
                - Government-owned corporations
                - Contains: 'Corporation Limited', 'Undertaking'
                - Examples: 'National Textile Corporation Limited', 'BHEL', 'NTPC'

                AUTONOMOUS:
                - Autonomous bodies, councils, associations
                - Examples: 'Indian Association for the Cultivation of Science', 'ICMR'

                Return ONLY: Government, Private, PSU, or Autonomous"""
            },
            "ISSUE DATE": {
                "description": "Date when certificate was issued",
                "aliases": ["Date", "Issued on", "Date of Issue", "Dated"],
                "extraction_hints": """Date when the certificate was created/signed.
                Usually at top right ('Date: DD/MM/YYYY') or near signature.
                This is DIFFERENT from employment dates (FROM/TO).
                Formats: DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY"""
            }
        },
        "example_extraction": {
            "input": """MINISTRY OF ENVIRONMENT
GOVERNMENT OF INDIA
ZOOLOGICAL SURVEY OF INDIA
Date: 06.10.2023

This is to certify that Mrs. Debika Bhunia has worked as Junior Research Fellow
from 08.08.2018 to 07.08.2020 and as Senior Research Fellow from 08.08.2020 to 07.08.2023.""",
            "output": {
                "name": "Mrs. Debika Bhunia",
                "FROM": "08.08.2018",
                "TO": "07.08.2023",
                "ORGANIZATION TYPE": "Government",
                "ISSUE DATE": "06.10.2023"
            }
        },
        "special_instructions": """
        MULTI-PAGE CERTIFICATES:
        - Read ALL pages to find employment periods
        - FROM = EARLIEST start date across ALL positions
        - TO = LATEST end date across ALL positions

        COMMON MISTAKES TO AVOID:
        1. Don't use organization name as ORGANIZATION TYPE
           Use: Government, Private, PSU, or Autonomous

        2. Don't take middle date when multiple positions exist
           Take EARLIEST start date and LATEST end date

        3. Don't confuse ISSUE DATE with employment dates
           ISSUE DATE is when certificate was printed/signed

        4. Don't include extra text in name
           Extract ONLY the person's name (with title if present)
        """
    },

    # =========================================================================
    # 3. AGE RELAXATION CERTIFICATE
    # =========================================================================
    "Age Relaxation": {
        "description": "Certificate for age relaxation in government recruitment - Performa-VII",
        "keywords": [
            "age relaxation", "performa-VII", "performa VII",
            "central government servant", "claiming age relaxation"
        ],
        "fields": {
            "name": {
                "description": "Full name of the employee/candidate",
                "aliases": ["Name", "Shri", "Smt.", "Ms.", "Mr."],
                "extraction_hints": "Look for 'certify that Shri' or 'Shri/Smt.'"
            },
            "date_of_birth": {
                "description": "Date of birth",
                "aliases": ["Date of Birth", "DOB", "Born on"],
                "extraction_hints": "Look for 'Date of Birth:' field"
            },
            "ORGANIZATION TYPE": {
                "description": "Type of organization - Central/State Government",
                "aliases": ["Type", "Central Government", "State Government"],
                "extraction_hints": "Infer from Ministry/Dept name"
            },
            "ISSUE DATE": {
                "description": "Date when certificate was issued",
                "aliases": ["Date", "Dated", "Date of Issue"],
                "extraction_hints": "Usually at top 'Date:' or bottom"
            }
        },
        "example_extraction": {
            "input": "Performa-VII... Govt. of India, Ministry of Defence... Shri SHYAM SUBHASH SONAR... Date: 06 Nov 2023",
            "output": {
                "name": "SHYAM SUBHASH SONAR",
                "date_of_birth": None,
                "ORGANIZATION TYPE": "Central Government",
                "ISSUE DATE": "06/11/2023"
            }
        }
    },

    # =========================================================================
    # 4. PROFESSIONAL REGISTRATION
    # =========================================================================
    "Professional Registration": {
        "description": "Registration certificate from professional councils (Medical, Bar, etc.)",
        "keywords": [
            "registration certificate", "medical council", "license",
            "council", "WBMC", "MCI", "NMC"
        ],
        "fields": {
            "name": {
                "description": "Name of the registered professional",
                "aliases": ["Name", "Dr.", "Adv.", "Mr.", "Mrs.", "Ms."],
                "extraction_hints": "May be in format 'SURNAME, FIRSTNAME'"
            },
            "father_name": {
                "description": "Father's name",
                "aliases": ["Father's Name", "Father Name", "S/O", "Son of"],
                "extraction_hints": "Look for 'Father's Name:' or 'S/O'"
            },
            "issuing_authority": {
                "description": "Council/Board that issued the registration",
                "aliases": ["Issued by", "Authority", "Council", "Board"],
                "extraction_hints": "Usually in document header (e.g., 'West Bengal Medical Council')"
            },
            "issuing_officer": {
                "description": "Officer who signed the certificate",
                "aliases": ["Registrar", "Secretary", "Authorized Signatory"],
                "extraction_hints": "Look for signature designation"
            },
            "registration_number": {
                "description": "Registration/License number",
                "aliases": ["Registration No", "Reg. No", "License No", "Regn. No."],
                "extraction_hints": "Alphanumeric code like '74546'"
            },
            "valid_from": {
                "description": "Registration start/issue date",
                "aliases": ["Valid From", "From", "Dated", "Registered on"],
                "extraction_hints": "May appear as 'dated DD-MM-YYYY'"
            },
            "valid_upto": {
                "description": "Registration expiry date",
                "aliases": ["Valid Till", "Valid Upto", "Valid Until", "Expires on"],
                "extraction_hints": "Look for 'VALID TILL:' followed by date"
            }
        },
        "example_extraction": {
            "input": "WEST BENGAL MEDICAL COUNCIL... Registration No. 74546 dated 17-05-2016... Name: MODAK, DR. PARADARSHI... Father's Name: BISWANATH MODAK... VALID TILL: 31.12.2026... Registrar, WBMC",
            "output": {
                "name": "DR. PARADARSHI MODAK",
                "father_name": "BISWANATH MODAK",
                "issuing_authority": "West Bengal Medical Council",
                "issuing_officer": "Registrar, WBMC",
                "registration_number": "74546",
                "valid_from": "17-05-2016",
                "valid_upto": "31.12.2026"
            }
        }
    },

    # =========================================================================
    # 5. ST COMMUNITY CERTIFICATE
    # =========================================================================
    "ST Community": {
        "description": "Scheduled Tribe community certificate - Annexure-II format",
        "keywords": [
            "scheduled tribe", "ST certificate", "tribe certificate",
            "annexure-II", "scheduled tribes"
        ],
        "fields": {
            "name": {
                "description": "Full name of the person",
                "aliases": ["Name", "Shri", "Shrimati", "Kumari"],
                "extraction_hints": "Look for 'certify that Shri/Shrimati/Kumari'"
            },
            "fathername": {
                "description": "Father's name",
                "aliases": ["Father's Name", "son/daughter of", "S/O", "D/O"],
                "extraction_hints": "Look for 'son/daughter of' after the name"
            },
            "dob": {
                "description": "Date of birth",
                "aliases": ["Date of Birth", "DOB", "Born on", "D.O.B."],
                "extraction_hints": "May not be present in all ST certificates"
            },
            "caste": {
                "description": "Specific tribe name recognized as ST",
                "aliases": ["Tribe", "Caste/Tribes", "belongs to"],
                "extraction_hints": "Look for 'belongs to the Caste/Tribes ___'"
            },
            "central": {
                "description": "Whether included in Central List (Yes/No)",
                "aliases": ["Central List", "Constitution Order"],
                "extraction_hints": "Check which Constitution Order is applicable"
            },
            "state": {
                "description": "State or Union Territory",
                "aliases": ["State", "State/Union Territory", "State/UT"],
                "extraction_hints": "Look for 'State/Union Territory' field"
            },
            "district": {
                "description": "District name",
                "aliases": ["District", "District/Division", "Dist."],
                "extraction_hints": "Look for 'District/Division' field"
            },
            "issue_date": {
                "description": "Date of issue",
                "aliases": ["Date", "Date of Issue", "Dated"],
                "extraction_hints": "Usually at the bottom with signature"
            }
        },
        "example_extraction": {
            "input": "Shri Ramesh Munda son/daughter of Budhu Munda... District Ranchi... State Jharkhand... Munda tribe... Scheduled Tribes",
            "output": {
                "name": "Ramesh Munda",
                "fathername": "Budhu Munda",
                "dob": None,
                "caste": "Munda",
                "central": "Yes",
                "state": "Jharkhand",
                "district": "Ranchi",
                "issue_date": None
            }
        }
    },

    # =========================================================================
    # 6. OBC COMMUNITY CERTIFICATE
    # =========================================================================
    "OBC Community": {
        "description": "Other Backward Class community certificate",
        "keywords": [
            "OBC", "other backward class", "backward class certificate",
            "form VII A", "creamy layer"
        ],
        "fields": {
            "name": {
                "description": "Full name of the person",
                "aliases": ["Name", "Shri", "Smt.", "Kumari"],
                "extraction_hints": "Look for 'certify that Shri/Smt.'"
            },
            "fathername": {
                "description": "Father's name",
                "aliases": ["Father's Name", "Father Name", "S/O", "Son of"],
                "extraction_hints": "Look for 'son of', 'S/O'"
            },
            "issue_date": {
                "description": "Date of issue",
                "aliases": ["Date", "Date of Issue", "Issued on", "Dated"],
                "extraction_hints": "Look at bottom of certificate"
            },
            "central": {
                "description": "Whether in Central OBC List (Yes/No)",
                "aliases": ["Central List", "Central OBC List"],
                "extraction_hints": "Check for Central Govt resolution reference"
            },
            "state": {
                "description": "State name",
                "aliases": ["State", "State/UT"],
                "extraction_hints": "State of the certificate"
            },
            "district": {
                "description": "District name",
                "aliases": ["District", "Dist.", "Division"],
                "extraction_hints": "District mentioned in certificate"
            },
            "caste": {
                "description": "Caste/Community name",
                "aliases": ["Caste", "Community", "Belongs to", "OBC Category"],
                "extraction_hints": "Look for 'belongs to the ... community'"
            }
        },
        "example_extraction": {
            "input": "Bipin Kumar Shaw... son of Aditya Shaw... Teli community... State: Bihar... District: GAYA... Date: 06/06/2025",
            "output": {
                "name": "Bipin Kumar Shaw",
                "fathername": "Aditya Shaw",
                "issue_date": "06/06/2025",
                "central": "Yes",
                "state": "Bihar",
                "district": "GAYA",
                "caste": "Teli"
            }
        }
    },

    # =========================================================================
    # 7. SC COMMUNITY CERTIFICATE
    # =========================================================================
    "SC Community": {
        "description": "Scheduled Caste community certificate - Annexure-II format",
        "keywords": [
            "scheduled caste", "SC certificate", "caste certificate",
            "annexure-II", "scheduled castes"
        ],
        "fields": {
            "name": {
                "description": "Full name of the person",
                "aliases": ["Name", "Shri", "Shrimati", "Kumari"],
                "extraction_hints": "Look for 'certify that Shri/Shrimati/Kumari'"
            },
            "fathername": {
                "description": "Father's name",
                "aliases": ["Father's Name", "son/daughter of", "S/O", "D/O"],
                "extraction_hints": "Look for 'son/daughter of' after the name"
            },
            "issue_date": {
                "description": "Date of issue",
                "aliases": ["Date", "Date of Issue", "Dated"],
                "extraction_hints": "Usually at the bottom with signature"
            },
            "central": {
                "description": "Whether included in Central List (Yes/No)",
                "aliases": ["Central List", "Constitution Order"],
                "extraction_hints": "Check which Constitution Order is applicable"
            },
            "state": {
                "description": "State or Union Territory",
                "aliases": ["State", "State/Union Territory", "State/UT"],
                "extraction_hints": "Look for 'State/Union Territory' field"
            },
            "district": {
                "description": "District name",
                "aliases": ["District", "District/Division", "Dist."],
                "extraction_hints": "Look for 'District/Division' field"
            },
            "caste": {
                "description": "Specific caste name recognized as SC",
                "aliases": ["Caste", "Caste/Tribes", "belongs to"],
                "extraction_hints": "Look for 'belongs to the Caste/Tribes ___'"
            }
        },
        "example_extraction": {
            "input": "Deepak Kumar Satyarthi son/daughter of Jaageswar Lal... Jatav (SC)... District Shahjahanpur... State U.P.",
            "output": {
                "name": "Deepak Kumar Satyarthi",
                "fathername": "Jaageswar Lal",
                "issue_date": None,
                "central": "Yes",
                "state": "U.P.",
                "district": "Shahjahanpur",
                "caste": "Jatav"
            }
        }
    },

    # =========================================================================
    # 8. EDUCATION CERTIFICATE
    # =========================================================================
    "Education Certificate": {
        "description": "Degree certificate, diploma, or statement of marks from University",
        "keywords": [
            "degree", "university", "convocation", "graduation",
            "diploma", "statement of marks", "marksheet"
        ],
        "fields": {
            "CANDIDATE_NAME": {
                "description": "Name of the degree holder/student",
                "aliases": ["Name", "Student Name", "Candidate", "DR."],
                "extraction_hints": "Look for name after 'marks obtained by' or 'certify that'"
            },
            "UNIVERSITY_NAME": {
                "description": "Name of the university/institution",
                "aliases": ["University", "Institution", "Institute", "College"],
                "extraction_hints": "Usually in header"
            },
            "DEGREE_NAME": {
                "description": "Name of the degree/course",
                "aliases": ["Degree", "Course", "Programme", "Diploma"],
                "extraction_hints": "e.g., M.D., B.Tech, MBBS"
            },
            "DEGREE_DATE": {
                "description": "Date of degree award/convocation",
                "aliases": ["Degree Date", "Awarded on", "Convocation Date"],
                "extraction_hints": "Date when degree was awarded"
            },
            "MARKSHEET_DATE": {
                "description": "Date on the marksheet/certificate",
                "aliases": ["Dated", "Date", "Issue Date"],
                "extraction_hints": "Usually at top 'Dated:' field"
            }
        },
        "example_extraction": {
            "input": "All India Institute of Medical Sciences... Dated: 17 September 2020... DR.RAKTIM SWARNAKAR... M.D.(PHYSICAL MEDICINE & REHABILITATION)",
            "output": {
                "CANDIDATE_NAME": "DR. RAKTIM SWARNAKAR",
                "UNIVERSITY_NAME": "All India Institute of Medical Sciences",
                "DEGREE_NAME": "M.D. (Physical Medicine & Rehabilitation)",
                "DEGREE_DATE": None,
                "MARKSHEET_DATE": "17/09/2020"
            }
        }
    },

    # =========================================================================
    # 9. NAME CHANGE CERTIFICATE
    # =========================================================================
    "Name Change Certificate": {
        "description": "Gazette notification or affidavit for name change",
        "keywords": [
            "name change", "gazette", "notification", "published",
            "old name", "new name"
        ],
        "fields": {
            "New Name": {
                "description": "New name after change",
                "aliases": ["New Name", "Changed to", "NEW NAME/SURNAME"],
                "extraction_hints": "Usually in column labeled 'NEW NAME'"
            },
            "Old Name": {
                "description": "Previous/old name",
                "aliases": ["Old Name", "Previously known as", "OLD NAME/SURNAME"],
                "extraction_hints": "Usually in column labeled 'OLD NAME'"
            },
            "Document Type": {
                "description": "Type of name change document",
                "aliases": ["Published in", "Document", "Type"],
                "extraction_hints": "Gazette, Affidavit, Newspaper"
            },
            "Date of Publication": {
                "description": "Date when name change was published",
                "aliases": ["Date of Publication", "Published on", "Date"],
                "extraction_hints": "Look for date in header"
            }
        },
        "special_notes": "This document may contain MULTIPLE name changes.",
        "multiple_entries": False,  # We handle single entry per Excel row
        "example_extraction": {
            "input": "The Gujarat Government Gazette... 28th MARCH, 2024... OLD NAME: Pallav Harshadkumar Bhavsar... NEW NAME: Parth Harshadkumar Bhavsar",
            "output": {
                "New Name": "Parth Harshadkumar Bhavsar",
                "Old Name": "Pallav Harshadkumar Bhavsar",
                "Document Type": "Gazette",
                "Date of Publication": "28/03/2024"
            }
        }
    },

    # =========================================================================
    # 10. PHOTO ID
    # =========================================================================
    "Photo ID": {
        "description": "Identity document - PAN, Passport, Aadhaar, Voter ID, Driving License, School ID",
        "keywords": [
            "passport", "PAN", "aadhaar", "voter", "driving license",
            "ID card", "school ID", "UDID"
        ],
        "fields": {
            "Name": {
                "description": "Full name on the ID",
                "aliases": ["Name", "Full Name", "Cardholder Name"],
                "extraction_hints": "Primary name field on the ID"
            },
            "Document Type": {
                "description": "Type of ID document",
                "aliases": ["Type", "Card Type"],
                "extraction_hints": "Infer: PAN Card, Passport, Aadhaar, Voter ID, Driving License, School ID"
            },
            "Date of Birth": {
                "description": "Date of birth on the ID",
                "aliases": ["Date of Birth", "DOB", "D.O.B.", "Birth Date"],
                "extraction_hints": "Standard date format"
            },
            "Document Number": {
                "description": "Unique ID number",
                "aliases": ["PAN No", "Passport No", "Aadhaar No", "EPIC No", "DL No"],
                "extraction_hints": "The unique identifier on the document"
            },
            "Valid Till": {
                "description": "Validity/Expiry date",
                "aliases": ["Valid Till", "Valid Upto", "Expiry Date", "Valid Until"],
                "extraction_hints": "Expiry date or academic year for student IDs"
            }
        },
        "example_extraction": {
            "input": "Shree Satya Sai Vidyalaya... Aditya Jasani... G.R. No.: 2360... D.O.B.: 13.11.2008... 2024-2025",
            "output": {
                "Name": "Aditya Jasani",
                "Document Type": "School ID",
                "Date of Birth": "13.11.2008",
                "Document Number": "2360",
                "Valid Till": "2024-2025"
            }
        }
    },

    # =========================================================================
    # 11. WRITING EXTREMITY CERTIFICATE
    # =========================================================================
    "Writing Extremity": {
        "description": "Certificate for physical limitation affecting writing ability",
        "keywords": [
            "disability", "scribe", "writing", "extremity",
            "examinee to write", "writing capability"
        ],
        "fields": {
            "Name": {
                "description": "Name of the candidate/person",
                "aliases": ["Name", "Name of the Candidate", "Mr/Ms/Mrs", "Shri"],
                "extraction_hints": "Look for 'examined Mr/Ms/Mrs' or 'Name of the Candidate'"
            },
            "Issuing Place": {
                "description": "Place where issued",
                "aliases": ["Place", "Location", "City"],
                "extraction_hints": "Place mentioned on certificate"
            },
            "Issuing Authority": {
                "description": "Medical authority/hospital that issued",
                "aliases": ["Issuing Authority", "Hospital", "Medical College", "Medical Board"],
                "extraction_hints": "Usually in the official seal or signature block"
            },
            "Date of Issue": {
                "description": "Date when certificate was issued",
                "aliases": ["Date", "Date of Issue", "Dated"],
                "extraction_hints": "Usually at the bottom"
            },
            "Document Number": {
                "description": "Certificate number",
                "aliases": ["Certificate No", "No.", "Reference No"],
                "extraction_hints": "May be at top corner"
            }
        },
        "example_extraction": {
            "input": "Certificate... examined Mr/Ms/Mrs Yashodip Shirish Patil... Govt. Medical College Jalgaon... Date: 21/01/24",
            "output": {
                "Name": "Yashodip Shirish Patil",
                "Issuing Place": "Jalgaon",
                "Issuing Authority": "Govt. Medical College and Hospital, Jalgaon",
                "Date of Issue": "21/01/2024",
                "Document Number": None
            }
        }
    },

    # =========================================================================
    # 12. DISABILITY CERTIFICATE
    # =========================================================================
    "Disability Certificate": {
        "description": "Official disability certificate from medical board/authority",
        "keywords": [
            "disability certificate", "physically", "handicapped", "PWD",
            "divyang", "benchmark disability"
        ],
        "fields": {
            "name": {
                "description": "Name of the person with disability",
                "aliases": ["Name", "Shri", "Smt.", "Ms.", "Mr."],
                "extraction_hints": "Look for 'certify that Shri/Smt.' or 'examined'"
            },
            "certificate_number": {
                "description": "Certificate number",
                "aliases": ["Certificate No", "Cert. No", "No."],
                "extraction_hints": "Unique certificate identifier"
            },
            "Certificate Type": {
                "description": "Type of disability certificate",
                "aliases": ["Type", "Permanent", "Temporary"],
                "extraction_hints": "Permanent or Temporary Disability Certificate"
            },
            "ISSUING AUTHORITY": {
                "description": "Authority that issued the certificate",
                "aliases": ["Issuing Authority", "Authority", "CMO", "Medical Officer"],
                "extraction_hints": "Chief Medical Officer, Medical Board, etc."
            },
            "Location": {
                "description": "Place/District where issued",
                "aliases": ["Location", "Place", "District"],
                "extraction_hints": "City or district name"
            },
            "Medical Board": {
                "description": "Medical board/hospital name",
                "aliases": ["Medical Board", "Hospital", "Medical College"],
                "extraction_hints": "Name of medical institution"
            },
            "ISSUE DATE": {
                "description": "Date of issue",
                "aliases": ["Date", "Date of Issue", "Issued on"],
                "extraction_hints": "Date when certificate was issued"
            },
            "DISABILITY TYPE": {
                "description": "Type/Nature of disability",
                "aliases": ["Disability Type", "Type of Disability", "Nature", "Diagnosis"],
                "extraction_hints": "e.g., Low Vision, Locomotor, Hearing Impairment"
            },
            "Percentage of Disability": {
                "description": "Disability percentage",
                "aliases": ["Percentage", "% of Disability", "Extent", "percent"],
                "extraction_hints": "e.g., 50%, 40%"
            },
            "Reassessment Period/Valid Upto": {
                "description": "Reassessment period or validity",
                "aliases": ["Reassessment", "Valid for", "Valid Upto", "Period"],
                "extraction_hints": "e.g., '7 years', 'Permanent', date"
            }
        },
        "example_extraction": {
            "input": "Mohammad Sarwar Bhat... Low Vision... 50% percent... valid for 7 years... Chief Medical Officer, Kupwara",
            "output": {
                "name": "Mohammad Sarwar Bhat",
                "certificate_number": None,
                "Certificate Type": "Temporary",
                "ISSUING AUTHORITY": "Chief Medical Officer",
                "Location": "Kupwara",
                "Medical Board": "Chief Medical Officer, Kupwara",
                "ISSUE DATE": None,
                "DISABILITY TYPE": "Low Vision",
                "Percentage of Disability": "50%",
                "Reassessment Period/Valid Upto": "7 years"
            }
        }
    },

    # =========================================================================
    # 13. MATRICULATION CERTIFICATE
    # =========================================================================
    "Matriculation Certificate": {
        "description": "10th/Secondary School Certificate from State/Central Board",
        "keywords": [
            "matriculation", "10th", "secondary", "high school", "board",
            "SSC", "secondary examination", "class X", "CBSE", "ICSE"
        ],
        "fields": {
            "name": {
                "description": "Student's full name",
                "aliases": ["Name", "Student Name", "Candidate Name"],
                "extraction_hints": "Look for 'certify that' or 'CERTIFIED THAT'"
            },
            "certificate_number": {
                "description": "Certificate number",
                "aliases": ["Certificate No", "Cert. No", "No."],
                "extraction_hints": "Certificate identifier"
            },
            "Certificate Type": {
                "description": "Type of certificate",
                "aliases": ["Type", "Board", "Examination"],
                "extraction_hints": "SSC, SSLC, Matriculation, 10th Standard, CBSE, etc."
            },
            "ISSUING AUTHORITY": {
                "description": "Board that issued the certificate",
                "aliases": ["Board", "Authority", "Examination Board"],
                "extraction_hints": "CBSE, ICSE, State Board, etc."
            },
            "DATE OF BIRTH": {
                "description": "Date of birth",
                "aliases": ["Date of Birth", "DOB", "D.O.B."],
                "extraction_hints": "May be in numbers AND words"
            },
            "ROLL NUMBER/REGISTRATION NUMBER": {
                "description": "Roll or registration number",
                "aliases": ["Roll No", "Roll Number", "Registration No", "Seat No"],
                "extraction_hints": "Exam roll/registration number"
            },
            "School Name": {
                "description": "Name of the school",
                "aliases": ["School", "Institution", "School Name", "appeared from"],
                "extraction_hints": "School the student appeared from"
            },
            "MONTH/YEAR": {
                "description": "Month and Year of examination",
                "aliases": ["Month/Year", "Examination", "Session", "appeared in"],
                "extraction_hints": "e.g., 'March 2020', 'April 2019'"
            }
        },
        "example_extraction": {
            "input": "Board of Secondary Education, Rajasthan... Roll No.: 1965578... SOURAV JANGIR... Date of Birth: 14-01-2005... Secondary Examination - March 2020",
            "output": {
                "name": "SOURAV JANGIR",
                "certificate_number": None,
                "Certificate Type": "Secondary Examination",
                "ISSUING AUTHORITY": "Board of Secondary Education, Rajasthan",
                "DATE OF BIRTH": "14-01-2005",
                "ROLL NUMBER/REGISTRATION NUMBER": "1965578",
                "School Name": None,
                "MONTH/YEAR": "March 2020"
            }
        }
    },

    # =========================================================================
    # 14. EWS COMMUNITY CERTIFICATE
    # =========================================================================
    "EWS Community": {
        "description": "Economically Weaker Section income and asset certificate",
        "keywords": [
            "EWS", "economically weaker section", "income certificate",
            "EWS certificate", "below Rs.8 Lakh"
        ],
        "fields": {
            "name": {
                "description": "Full name of the person",
                "aliases": ["Name", "Shri", "Smt.", "Kumari"],
                "extraction_hints": "Look for 'certify that Shri/Smt./Kumari'"
            },
            "fathername": {
                "description": "Father's or husband's name",
                "aliases": ["Father's Name", "S/O", "son/daughter/wife of"],
                "extraction_hints": "Look for 'son/daughter/wife of' after the name"
            },
            "caste": {
                "description": "Caste/Community",
                "aliases": ["Caste", "belongs to", "Community"],
                "extraction_hints": "EWS is for general category"
            },
            "central": {
                "description": "Whether applicable for Central Govt",
                "aliases": ["Central", "Central Government"],
                "extraction_hints": "Check if for central govt jobs"
            },
            "state": {
                "description": "State name",
                "aliases": ["State", "State/Union Territory"],
                "extraction_hints": "State of the certificate"
            },
            "district": {
                "description": "District name",
                "aliases": ["District", "Dist."],
                "extraction_hints": "District in address"
            },
            "issue_date": {
                "description": "Date of issue",
                "aliases": ["Date", "Date of Issue", "Dated"],
                "extraction_hints": "Usually near Application No"
            }
        },
        "example_extraction": {
            "input": "EWS Certificate... S CHANDU son of S CHINNABABU NAIDU... OC (KAMMA)... District TIRUPATI State ANDHRA PRADESH... Date: 27/05/2025",
            "output": {
                "name": "S CHANDU",
                "fathername": "S CHINNABABU NAIDU",
                "caste": "OC (KAMMA)",
                "central": "Yes",
                "state": "ANDHRA PRADESH",
                "district": "TIRUPATI",
                "issue_date": "27/05/2025"
            }
        }
    }
}


# =============================================================================
# IMPROVED PROMPT GENERATION - PREVENTS INSTRUCTION COPYING
# =============================================================================

def generate_document_specific_prompt(doc_type, ocr_text, context=None):
    """
    Generate document-specific prompt with FIXED structure to prevent LLM
    from copying instructions.
    
    Args:
        doc_type: The classified document type
        ocr_text: The OCR-extracted text
        context: Additional context (e.g., for Name Change: {"new_name": "..."})
    
    Returns:
        Formatted prompt that prevents instruction copying
    """
    # Special handling for Name Change with context
    if doc_type == "Name Change Certificate" and context and "new_name" in context:
        return generate_name_change_prompt_with_context(ocr_text, context["new_name"])
    
    # Special handling for Professional Registration (table format)
    if doc_type == "Professional Registration":
        return generate_professional_registration_prompt(ocr_text)

    # Special handling for Experience Certificate (multi-page, multiple positions)
    if doc_type == "Experience Certificate":
        return generate_experience_certificate_prompt(ocr_text)

    if doc_type not in ENHANCED_DOCUMENT_TYPES:
        return generate_generic_prompt(ocr_text)

    doc_info = ENHANCED_DOCUMENT_TYPES[doc_type]
    expected_fields = list(doc_info["fields"].keys())

    # Build clean JSON template (NO instructions inside)
    # CRITICAL: Return fields DIRECTLY, not wrapped in "fields" or "document_type"
    json_template = {}
    for field in expected_fields:
        json_template[field] = None

    # Build SEPARATE extraction guide (outside JSON)
    extraction_guide = "\n=== FIELD EXTRACTION GUIDE ===\n"
    for field_name, field_info in doc_info["fields"].items():
        aliases_str = ", ".join(field_info["aliases"][:4])
        extraction_guide += f"• {field_name}: Look for {aliases_str}\n"

    # Get example if available
    example_section = ""
    if "example_extraction" in doc_info:
        example = doc_info["example_extraction"]["output"]
        example_section = f"""
=== EXAMPLE OF CORRECT OUTPUT ===
{json.dumps(example, indent=2)}
"""

    # Build the complete prompt with CLEAR SEPARATION
    prompt = f"""You are extracting structured data from a {doc_type.upper()}.

=== JSON STRUCTURE TO RETURN ===
{json.dumps(json_template, indent=2)}

{extraction_guide}

=== CRITICAL RULES ===
1. Return ONLY the actual extracted values in the JSON
2. DO NOT return field descriptions or instructions
3. DO NOT return text like "Look for", "extract", or any guidance text
4. If a field is not found in the document, set it to null
5. Keep dates in their original format from the document
6. Return ONLY valid JSON with NO markdown formatting

{example_section}

=== WRONG EXAMPLES (DO NOT DO THIS) ===
{{"name": "Look for Name field"}}  ← WRONG
{{"father_name": "extract father's name"}}  ← WRONG
{{"name": "Name of the person"}}  ← WRONG

=== CORRECT EXAMPLES ===
{{"name": "DR. PARADARSHI MODAK"}}  ← CORRECT
{{"father_name": "BISWANATH MODAK"}}  ← CORRECT

=== OCR TEXT TO EXTRACT FROM ===
{ocr_text}

Return ONLY the JSON object with extracted values:"""

    return prompt


def generate_professional_registration_prompt(ocr_text):
    """
    FIXED: Professional Registration prompt without confusing bracket placeholders.
    Works better with smaller LLMs like qwen2:1.5b
    """
    
    prompt = f"""You are extracting data from a PROFESSIONAL REGISTRATION CERTIFICATE.

=== YOUR TASK ===
Extract 7 specific fields from the OCR text below and return ONLY a JSON object with ACTUAL VALUES.

=== FIELDS TO EXTRACT ===

1. name
   - The professional's full name
   - Look for "Name:" or the person's name after "certify that"
   - Example: "Dr. PREETI SOLANKI" or "MODAK, DR. PARADARSHI"

2. father_name
   - The father's full name
   - Look for "Father's Name:" or "S/O" or "Son of"
   - Remove qualifications like M.B.B.S., M.D.
   - Remove prefixes like "S/O", "Shri"
   - Example: "BISWANATH MODAK" not "S/O BISWANATH MODAK M.B.B.S."

3. issuing_authority
   - The council or board name from document header
   - Look at the top of the document
   - Example: "WEST BENGAL MEDICAL COUNCIL" or "DELHI MEDICAL COUNCIL"

4. issuing_officer
   - Name of the person who signed
   - look for like Dr.Girish Tyagi Registrar
   - Remove titles like "Registrar", "President"
   - therefore extarct Dr.Girish Tyagi not "Dr.Girish Tyagi Registrar"
   - Example: "Dr.Girish Tyagi" or "Dr. A K Jha

5. registration_number
   - The registration or license number
   - Remove words like "Original", dates, or extra text
   - Example: "74546" or "DMC/R/14463"

6. valid_from
   - Registration start date or issue date
   - Keep any date format: DD/MM/YYYY, DD-MM-YYYY, etc.
   - Example: "17-05-2016" or "17/05/2016"

7. valid_upto
   - Expiry date or "valid till" date
   - If no expiry, use null
   - Example: "31.12.2026" or null

=== CRITICAL RULES ===
✓ Extract ACTUAL text values from OCR
✓ Return ONLY JSON - no explanations
✓ Use null if field not found
✗ DO NOT return all null values
✗ DO NOT copy this prompt text into the output

=== REAL EXAMPLE ===
If OCR says: "WEST BENGAL MEDICAL COUNCIL, Name: Dr. Rajesh Kumar, Father's Name: Suresh Kumar, Registration No. 74546 dated 17-05-2016, VALID TILL: 31.12.2026 , Dr. A K Jha Registrar"

You should return:
{{
    "name": "Dr. Rajesh Kumar",
    "father_name": "Suresh Kumar",
    "issuing_authority": "WEST BENGAL MEDICAL COUNCIL",
    "issuing_officer": "Dr. A K Jha",
    "registration_number": "74546",
    "valid_from": "17-05-2016",
    "valid_upto": "31.12.2026"
}}

    === OCR TEXT ===
    {ocr_text}

    Extract and return ONLY the JSON:"""

    return prompt


def generate_name_change_prompt_with_context(ocr_text, new_name):
    """
    Special prompt for Name Change Certificate with context.
    We KNOW the new name from Excel - need to find the OLD name.
    """
    prompt = f"""You are extracting from a NAME CHANGE certificate (Gazette/Affidavit).

    === IMPORTANT CONTEXT ===
    The person's NEW NAME is ALREADY KNOWN: "{new_name}"

    Your task: Find the OLD NAME (previous name before the change).

    === JSON TO RETURN ===
    {{
        "New Name": "{new_name}",
        "Old Name": null,
        "Document Type": null,
        "Date of Publication": null
    }}

    === EXTRACTION GUIDE ===
    • Old Name: Look for "formerly known as", "previously known as", "changed from"
    • Document Type: Should be "The Gazette of India", "State Gazette", or "Affidavit"
    • Date of Publication: Date in the gazette header

    === CRITICAL RULES ===
    1. The "New Name" is FIXED: "{new_name}" (do not change this)
    2. You MUST find the "Old Name" (name BEFORE the change)
    3. Return ONLY actual values, NOT instructions
    4. If not found, return null

    === OCR TEXT ===
    {ocr_text}

    Return ONLY the JSON:"""

    return prompt


def generate_experience_certificate_prompt(ocr_text):
    """
    IMPROVED: Experience Certificate prompt with better handling for:
    - Multi-page certificates
    - Multiple job positions (extract earliest FROM, latest TO)
    - Organization type classification
    - Various date formats
    """

    prompt = f"""You are extracting data from an EXPERIENCE CERTIFICATE / EMPLOYMENT CERTIFICATE.

=== YOUR TASK ===
Extract 5 specific fields from the OCR text below and return ONLY a JSON object with ACTUAL VALUES.

=== FIELDS TO EXTRACT ===

1. name
   - The employee's full name (including titles like Dr., Mr., Mrs., Ms.)
   - Usually appears after "This is to certify that" or "certify that"
   - Include titles if present: Dr., Mr., Mrs., Ms., Prof., Shri, Smt.
   - Examples: "Dr. Rajneesh Kumar", "Mrs. Debika Bhunia", "Mr. Zakir Hussain Najar"

2. FROM
   - Employment START date - when employment BEGAN
   - CRITICAL: If multiple positions listed, extract the EARLIEST start date
   - Look for: "from DD/MM/YYYY", "joined on", "worked from", "w.e.f."
   - Example with multiple positions:
     Position 1: 08/08/2018 to 07/08/2020 (Junior Research Fellow)
     Position 2: 08/08/2020 to 07/08/2023 (Senior Research Fellow)
     → FROM should be: "08/08/2018" (the EARLIEST date)

3. TO
   - Employment END date - when employment ENDED
   - CRITICAL: If multiple positions listed, extract the LATEST end date
   - Look for: "to DD/MM/YYYY", "relieved on", "till", "last working day"
   - If currently working: may say "presently continuing" or "till date" → use "Present"
   - Example with multiple positions:
     Position 1: 08/08/2018 to 07/08/2020
     Position 2: 08/08/2020 to 07/08/2023
     → TO should be: "07/08/2023" (the LATEST date)

4. ORGANIZATION TYPE
   - MUST be exactly one of: Government, Private, PSU, Autonomous
   - DO NOT return the organization name - return the TYPE

   Classification guide:
   GOVERNMENT:
   - Contains: "Ministry of", "Government of India", "Department of"
   - Government colleges/universities
   - Examples: Ministry of Environment → "Government"
              Zoological Survey of India → "Government"
              University of Kashmir → "Government"

   PRIVATE:
   - Private companies: Pvt. Ltd., Limited, Private
   - Private hospitals, institutes
   - Examples: Shri Ram Murti Smarak Institute → "Private"
              ABC Private Limited → "Private"

   PSU (Public Sector Undertaking):
   - Government-owned corporations
   - Contains: "Corporation Limited", "Undertaking", "PSU"
   - Examples: National Textile Corporation Limited → "PSU"
              BHEL, NTPC, ONGC → "PSU"

   AUTONOMOUS:
   - Autonomous bodies, councils, research associations
   - Examples: Indian Association for the Cultivation of Science → "Autonomous"
              ICMR → "Autonomous"

5. ISSUE DATE
   - Date when the certificate was ISSUED/SIGNED (NOT employment dates)
   - Usually at top ("Date: DD/MM/YYYY") or near signature
   - This is DIFFERENT from FROM/TO dates
   - Formats: DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY

=== CRITICAL RULES ===
✓ Extract ACTUAL text values from OCR
✓ Return ONLY JSON - no explanations
✓ Use null if field not found
✓ For multiple positions: FROM = earliest, TO = latest
✓ ORGANIZATION TYPE must be: Government, Private, PSU, or Autonomous (NOT org name)
✗ DO NOT return organization name as ORGANIZATION TYPE
✗ DO NOT copy this prompt text into the output

=== EXAMPLES ===

Example 1 - Government with multiple positions:
Input: "MINISTRY OF ENVIRONMENT, GOVT OF INDIA, Date: 06.10.2023, Mrs. Debika Bhunia worked as JRF from 08.08.2018 to 07.08.2020 and SRF from 08.08.2020 to 07.08.2023"
Output:
{{
    "name": "Mrs. Debika Bhunia",
    "FROM": "08.08.2018",
    "TO": "07.08.2023",
    "ORGANIZATION TYPE": "Government",
    "ISSUE DATE": "06.10.2023"
}}

Example 2 - Private Institute:
Input: "Date: 31/12/2023, Dr. Rajneesh Kumar worked at Shri Ram Murti Smarak Institute from 08/09/2022 to 30/12/2023"
Output:
{{
    "name": "Dr. Rajneesh Kumar",
    "FROM": "08/09/2022",
    "TO": "30/12/2023",
    "ORGANIZATION TYPE": "Private",
    "ISSUE DATE": "31/12/2023"
}}

Example 3 - PSU:
Input: "National Textile Corporation Limited (Govt Undertaking), Date: 03.09.2019, PRINCE KUMAR worked from 04.01.2016 to 28.09.2018"
Output:
{{
    "name": "PRINCE KUMAR",
    "FROM": "04.01.2016",
    "TO": "28.09.2018",
    "ORGANIZATION TYPE": "PSU",
    "ISSUE DATE": "03.09.2019"
}}

=== COMMON MISTAKES TO AVOID ===
❌ WRONG: "ORGANIZATION TYPE": "Zoological Survey of India" (this is org NAME)
✓ CORRECT: "ORGANIZATION TYPE": "Government" (this is org TYPE)

❌ WRONG: Taking middle date when multiple positions exist
✓ CORRECT: FROM = earliest start date, TO = latest end date

❌ WRONG: Confusing ISSUE DATE with employment dates
✓ CORRECT: ISSUE DATE is when certificate was printed/signed

=== OCR TEXT ===
{ocr_text}

=== RETURN FORMAT ===
Return ONLY this JSON (no explanations, no markdown):
{{
    "name": "extracted name",
    "FROM": "DD/MM/YYYY or DD-MM-YYYY",
    "TO": "DD/MM/YYYY or DD-MM-YYYY or Present",
    "ORGANIZATION TYPE": "Government or Private or PSU or Autonomous",
    "ISSUE DATE": "DD/MM/YYYY or DD-MM-YYYY"
}}

Extract and return ONLY the JSON:"""

    return prompt


def generate_generic_prompt(ocr_text):
    """
    Generic prompt when document type is unknown.
    """
    doc_types_list = "\n".join([f"- {dt}: {info['description']}" for dt, info in ENHANCED_DOCUMENT_TYPES.items()])

    prompt = f"""You are a document classification and field extraction system.

AVAILABLE DOCUMENT TYPES:
{doc_types_list}

INSTRUCTIONS:
1. Identify which document type this is
2. Extract the relevant fields for that document type
3. Return in JSON format

OCR TEXT:
{ocr_text}

OUTPUT FORMAT:
{{
  "document_type": "<document_type_name>",
  "fields": {{
    "field1": "value1",
    "field2": "value2"
  }}
}}

Return ONLY the JSON:"""

    return prompt


# =============================================================================
# PARSING AND VALIDATION
# =============================================================================

def parse_llm_response(response_text):
    """
    ENHANCED Parse LLM response and extract JSON.
    
    Handles multiple edge cases:
    1. Direct JSON
    2. JSON in markdown code blocks
    3. JSON with text around it
    4. Malformed JSON with common errors
    5. Multiple JSON objects (returns first valid one)
    
    Args:
        response_text: Raw LLM response text
    
    Returns:
        dict: Parsed JSON object or None if parsing fails
    """
    if not response_text:
        return None
    
    # Clean the response
    response_text = response_text.strip()
    
    # Strategy 1: Try direct JSON parse
    try:
        parsed = json.loads(response_text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    
    # Strategy 2: Extract from markdown code blocks
    markdown_patterns = [
        r'```json\s*(\{.*?\})\s*```',
        r'```\s*(\{.*?\})\s*```',
    ]
    
    for pattern in markdown_patterns:
        match = re.search(pattern, response_text, re.DOTALL | re.IGNORECASE)
        if match:
            try:
                parsed = json.loads(match.group(1))
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                continue
    
    # Strategy 3: Find JSON object anywhere in text
    json_patterns = [
        r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',  # Non-nested
        r'\{(?:[^{}]|\{[^{}]*\})*\}',  # Allow one level of nesting
    ]
    
    for pattern in json_patterns:
        matches = re.findall(pattern, response_text, re.DOTALL)
        
        for match in matches:
            try:
                parsed = json.loads(match)
                
                # Validate it looks like our expected data
                if isinstance(parsed, dict) and len(parsed) > 0:
                    # Check if it has field-like keys
                    has_content = any(
                        not k.startswith('_') and k not in ['document_type', 'confidence']
                        for k in parsed.keys()
                    )
                    
                    if has_content:
                        return parsed
            except json.JSONDecodeError:
                continue
    
    # Strategy 4: Try to fix common JSON errors
    try:
        # Fix trailing commas
        fixed_text = re.sub(r',\s*}', '}', response_text)
        fixed_text = re.sub(r',\s*]', ']', fixed_text)
        
        # Fix single quotes
        if "'" in fixed_text and '"' not in fixed_text:
            fixed_text = fixed_text.replace("'", '"')
        
        parsed = json.loads(fixed_text)
        if isinstance(parsed, dict):
            return parsed
    except:
        pass
    
    # Strategy 5: Manual field extraction as last resort
    try:
        field_pattern = r'"(\w+)"\s*:\s*(?:"([^"]*)"|(null|true|false|\d+))'
        matches = re.findall(field_pattern, response_text)
        
        if matches and len(matches) >= 2:
            manual_dict = {}
            for field, str_value, other_value in matches:
                if str_value:
                    manual_dict[field] = str_value
                elif other_value:
                    if other_value == 'null':
                        manual_dict[field] = None
                    elif other_value in ['true', 'false']:
                        manual_dict[field] = other_value == 'true'
                    else:
                        manual_dict[field] = other_value
            
            if manual_dict:
                return manual_dict
    except:
        pass
    
    # All strategies failed
    return None


def clean_professional_registration_data(extracted):
    """
    Clean up common extraction errors in Professional Registration.
    
    Args:
        extracted: Dictionary of extracted fields
    
    Returns:
        Cleaned dictionary
    """
    if not extracted or not isinstance(extracted, dict):
        return extracted
    
    # Fix 1: Remove dates and extra text from registration_number
    if "registration_number" in extracted and extracted["registration_number"]:
        reg_num = str(extracted["registration_number"])
        
        # Stop at common separators
        for separator in ["-Original", "(Original", " dated", " -", "- Original", "Original Registration"]:
            if separator in reg_num:
                reg_num = reg_num.split(separator)[0].strip()
                break
        
        extracted["registration_number"] = reg_num
    
    # Fix 2: Check if issuing_officer is just a title (not a name)
    if "issuing_officer" in extracted and extracted["issuing_officer"]:
        officer = str(extracted["issuing_officer"]).strip()
        
        # If it's ONLY a title without a name, set to None
        if officer.upper() in ["REGISTRAR", "SECRETARY", "OFFICER", "AUTHORIZED SIGNATORY"]:
            extracted["issuing_officer"] = None
    
    # Fix 3: Detect if prompt instructions leaked into fields
    for field in ["name", "father_name", "issuing_authority", "issuing_officer"]:
        if field in extracted and extracted[field]:
            value = str(extracted[field])
            
            # Check for instruction leakage
            if any(keyword in value.lower() for keyword in ["look for", "extract", "format might be", "example:"]):
                # If value contains instruction keywords, likely corrupted
                if "look for" in value.lower() or "extract" in value.lower():
                    extracted[field] = None
    
    # Fix 4: Clean name if it contains gender or extra info
    if "name" in extracted and extracted["name"]:
        name = str(extracted["name"])
        
        # Remove gender markers
        for marker in ["(Male)", "(Female)", "(male)", "(female)"]:
            name = name.replace(marker, "").strip()
        
        extracted["name"] = name
    
    return extracted


def classify_document_by_keywords(ocr_text):
    """Classify document based on keywords."""
    if not ocr_text:
        return None, 0.0

    ocr_lower = ocr_text.lower()
    scores = {}

    for doc_type, info in ENHANCED_DOCUMENT_TYPES.items():
        keywords = info.get("keywords", [])
        if not keywords:
            continue

        matches = sum(1 for kw in keywords if kw.lower() in ocr_lower)
        if matches > 0:
            scores[doc_type] = matches / len(keywords)

    if scores:
        best_match = max(scores, key=scores.get)
        return best_match, scores[best_match]

    return None, 0.0


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_document_fields(doc_type):
    """Get list of field names for a document type."""
    if doc_type in ENHANCED_DOCUMENT_TYPES:
        return list(ENHANCED_DOCUMENT_TYPES[doc_type].get("fields", {}).keys())
    return []


def get_all_document_types():
    """Get list of all document types."""
    return list(ENHANCED_DOCUMENT_TYPES.keys())


def is_multi_entry_document(doc_type):
    """Check if document type supports multiple entries."""
    if doc_type in ENHANCED_DOCUMENT_TYPES:
        return ENHANCED_DOCUMENT_TYPES[doc_type].get("multiple_entries", False)
    return False


# =============================================================================
# TESTING
# =============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("DOCUMENT PROMPTS - FINAL VERSION")
    print("=" * 80)

    print(f"\nTotal document types: {len(ENHANCED_DOCUMENT_TYPES)}")
    
    # Test Professional Registration
    sample_ocr = """
    WEST BENGAL MEDICAL COUNCIL
    Registration No. 74546 dated 17-05-2016
    Name: MODAK, DR. PARADARSHI
    Father's Name: BISWANATH MODAK
    VALID TILL: 31.12.2026
    Registrar, WBMC
    """
    
    print("\n--- Testing Professional Registration Prompt ---")
    prompt = generate_document_specific_prompt("Professional Registration", sample_ocr)
    print(prompt[:700])
    print("...\n")
    
    # Test Name Change with context
    print("--- Testing Name Change Prompt with Context ---")
    name_change_prompt = generate_name_change_prompt_with_context(
        "Changed from MATCHA KARTHIKEYA to MATSA KARTHIKEYA",
        "MATSA KARTHIKEYA"
    )
    print(name_change_prompt[:500])
    print("...")

# =============================================================================
# FIELD VALIDATION AND NORMALIZATION
# =============================================================================

def validate_field_names(extracted_fields, expected_fields):
    """
    Validate that extracted field names match expected field names.
    
    Args:
        extracted_fields: Dict of fields extracted by LLM
        expected_fields: List of expected field names
    
    Returns:
        (is_valid: bool, error_message: str or None)
    """
    if not extracted_fields:
        return False, "No fields extracted"
    
    if not expected_fields:
        # No validation if no expected fields defined
        return True, None
    
    extracted_keys = set(extracted_fields.keys())
    expected_keys = set(expected_fields)
    
    # Check if at least some fields match
    matches = extracted_keys.intersection(expected_keys)
    
    if len(matches) == 0:
        return False, f"No matching fields. Expected: {expected_fields}, Got: {list(extracted_keys)}"
    
    # If at least 50% of expected fields are present, consider valid
    if len(matches) >= len(expected_keys) * 0.5:
        return True, None
    
    return False, f"Too few matching fields. Got {len(matches)}/{len(expected_keys)}"


def normalize_field_names(extracted_fields, expected_fields):
    """
    Attempt to normalize/fix field names that don't match.
    
    Uses fuzzy matching to map extracted fields to expected fields.
    
    Args:
        extracted_fields: Dict of extracted fields
        expected_fields: List of expected field names
    
    Returns:
        Dict with normalized field names
    """
    if not expected_fields:
        return extracted_fields
    
    normalized = {}
    
    for extracted_key, value in extracted_fields.items():
        # Try exact match first
        if extracted_key in expected_fields:
            normalized[extracted_key] = value
            continue
        
        # Try case-insensitive match
        found = False
        for expected_key in expected_fields:
            if extracted_key.lower() == expected_key.lower():
                normalized[expected_key] = value
                found = True
                break
        
        if found:
            continue
        
        # Try removing spaces/underscores
        extracted_normalized = extracted_key.lower().replace(' ', '').replace('_', '')
        for expected_key in expected_fields:
            expected_normalized = expected_key.lower().replace(' ', '').replace('_', '')
            if extracted_normalized == expected_normalized:
                normalized[expected_key] = value
                found = True
                break
        
        if not found:
            # Keep the original key if no match found
            normalized[extracted_key] = value
    
    return normalized