"""
Timetable Parser & Official Schedule Extraction
Extracted directly from NWKRTC / KSRTC Bus Stand Timetables (Uttara Kannada Region):

IMAGE 1 - Gokarna NWKSRTC Bus Stand (Bus Timings from Gokarna)
IMAGE 2 - Kumta Bus Stand: Hegade, Kagal, Aghanashini, Moslesala, Masur, Vanalli
IMAGE 3 - Kumta Bus Stand: Chippihakla Route, Kimani Route, Katagal Route
IMAGE 4 - Kumta Bus Stand: Honnavar Route & Yellapur Route
IMAGE 5 - Kumta Bus Stand: Gokarna Route, Madangeri Route (Special), Shivamogga/Bengaluru Route
IMAGE 6 - Kumta Bus Stand: Siddapura Route (44 Total Buses)
IMAGE 7 - Inter-regional (Karwar, Panaji, Madgaon, Dandeli, Ankola) Routes
IMAGE 8 - Kumta to Ankola / Karwar Route Timetable

Contact: Gokarna NWKSRTC Bus Stand - 08386-256233
NOTE: All times are departure times. Timings subject to change.
"""

import json
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist() -> datetime:
    """Return current wall-clock time in Asia/Kolkata (IST) regardless of server timezone."""
    return datetime.now(IST)

# ============================================================
# IMAGE 1: GOKARNA NWKSRTC BUS STAND — BUS TIMINGS FROM GOKARNA
# ============================================================
GOKARNA_STAND_SCHEDULE = [
    {"time": "05:45", "destination": "Hubli",              "type": "Express",  "code": "GOK-HUB"},
    {"time": "06:00", "destination": "Sullia Brahmavara",  "type": "Ordinary", "code": "GOK-SUL"},
    {"time": "06:45", "destination": "Mysore",             "type": "Express",  "code": "GOK-MYS"},
    {"time": "06:45", "destination": "Hosapete",           "type": "Express",  "code": "GOK-HOS"},
    {"time": "07:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "07:00", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "07:00", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "07:00", "destination": "Agragona",           "type": "Ordinary", "code": "GOK-AGR"},
    {"time": "07:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "07:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "08:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "08:00", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "08:00", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "08:00", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "08:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "08:15", "destination": "Margoa",             "type": "Express",  "code": "GOK-MAR"},
    {"time": "08:15", "destination": "Gangakolli",         "type": "Ordinary", "code": "GOK-GKO"},
    {"time": "08:30", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "08:30", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "09:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "09:05", "destination": "Dandbag",            "type": "Ordinary", "code": "GOK-DAN"},
    {"time": "09:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "09:15", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "09:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "09:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "09:15", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "09:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "10:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "10:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "10:15", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "10:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "10:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "10:15", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "10:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "10:45", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "10:45", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "11:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "11:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "11:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "11:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "11:30", "destination": "Agragona",           "type": "Ordinary", "code": "GOK-AGR"},
    {"time": "11:45", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "12:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "12:00", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "12:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "12:15", "destination": "Gangakolli",         "type": "Ordinary", "code": "GOK-GKO"},
    {"time": "12:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "12:30", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "12:45", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "12:45", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "13:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "13:00", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "13:00", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "13:15", "destination": "Tadadi",             "type": "Ordinary", "code": "GOK-TAD"},
    {"time": "13:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "13:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "13:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "13:45", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "14:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "14:00", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "14:00", "destination": "Mantralay",          "type": "Express",  "code": "GOK-MNT"},
    {"time": "14:15", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "14:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "14:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "14:30", "destination": "Hubli",              "type": "Express",  "code": "GOK-HUB"},
    {"time": "14:45", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "15:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "15:00", "destination": "Agragona",           "type": "Ordinary", "code": "GOK-AGR"},
    {"time": "15:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "15:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "15:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "15:30", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "15:30", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "16:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "16:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "16:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "16:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "16:30", "destination": "Agragona",           "type": "Ordinary", "code": "GOK-AGR"},
    {"time": "16:30", "destination": "Gangakolli",         "type": "Ordinary", "code": "GOK-GKO"},
    {"time": "17:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "17:00", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "17:00", "destination": "Bengaluru (VKS)",    "type": "Volvo",    "code": "GOK-BLR"},
    {"time": "17:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "17:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "17:15", "destination": "Dandbag",            "type": "Ordinary", "code": "GOK-DAN"},
    {"time": "17:30", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "17:45", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "18:00", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "18:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "18:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "18:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "18:15", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "18:45", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "19:00", "destination": "Bengaluru (VKS)",    "type": "Volvo",    "code": "GOK-BLR"},
    {"time": "19:15", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "19:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "19:15", "destination": "Belekhan",           "type": "Ordinary", "code": "GOK-BEL"},
    {"time": "19:15", "destination": "Agragona",           "type": "Ordinary", "code": "GOK-AGR"},
    {"time": "19:45", "destination": "Ankola",             "type": "Ordinary", "code": "GOK-ANK"},
    {"time": "20:15", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "20:15", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
    {"time": "20:45", "destination": "Kumta",              "type": "Ordinary", "code": "GOK-KUM"},
    {"time": "20:45", "destination": "Juga",               "type": "Ordinary", "code": "GOK-JUG"},
    {"time": "22:30", "destination": "Gangavali",          "type": "Ordinary", "code": "GOK-GAN"},
]

# ============================================================
# IMAGE 2: KUMTA BUS STAND — DEPARTURE TIMES FROM KUMTA
# (Hegade, Aghanashini, Vanalli, Moslesala, Kagal, Masur)
# ============================================================
KUMTA_HEGADE_SCHEDULE = [
    "06:00","06:30","07:00","07:30","08:00","08:20","08:40","09:00","09:20",
    "09:40","10:00","10:20","10:40","11:00","11:20","11:40","12:00","12:20",
    "12:40","13:00","13:20","13:40","14:00","14:20","14:40","15:00","15:20",
    "15:40","16:00","16:20","16:40","17:00","17:20","17:40","18:00","18:20",
    "19:00","19:20","19:40","20:00","20:20","20:40","21:00","21:20"
]

KUMTA_AGHANASHINI_SCHEDULE = [
    "07:00","07:30","08:00","08:30","09:30","10:00","11:00","11:30","12:00",
    "12:30","13:00","13:30","13:45","14:00","15:00","15:30","16:00","16:45",
    "17:30","18:30","19:30","20:30","21:30"
]

KUMTA_VANALLI_SCHEDULE = [
    "06:30","07:00","07:30","08:00","08:30","09:30","10:00","11:00","11:30",
    "12:00","12:30","13:00","13:30","14:00","14:30","15:00","15:30","16:30",
    "18:00","18:30"
]

KUMTA_MOSLESALA_SCHEDULE = [
    "06:30","08:15","08:45","09:45","10:45","12:45","13:45","14:45","15:45",
    "16:45","17:10","18:10","19:00"
]

KUMTA_KAGAL_SCHEDULE = ["10:15","11:45","14:10"]

KUMTA_MASUR_SCHEDULE = ["07:30","14:35","15:30","17:00"]

# ============================================================
# IMAGE 3: KUMTA BUS STAND — CHIPPIHAKLA, KIMANI, KATAGAL ROUTES
# ============================================================
KUMTA_CHIPPIHAKLA_SCHEDULE = [
    {"time": "06:30", "to": "Honnavar"},
    {"time": "07:00", "to": "Honnavar"},
    {"time": "07:15", "to": "Honnavar"},
    {"time": "07:45", "to": "Taribagil - Honnavar"},
    {"time": "08:00", "to": "Dhareshwar"},
    {"time": "09:00", "to": "Gore"},
    {"time": "09:20", "to": "Chippihkala - Honnavar"},
    {"time": "10:00", "to": "Honnavar"},
    {"time": "11:00", "to": "Honnavar"},
    {"time": "12:15", "to": "Honnavar"},
    {"time": "13:45", "to": "Chippihkala - Honnavar"},
    {"time": "15:45", "to": "Chippihkala - Honnavar"},
    {"time": "16:00", "to": "Gore"},
    {"time": "17:00", "to": "Honnavar"},
    {"time": "17:15", "to": "Chippihkala - Honnavar"},
    {"time": "19:15", "to": "Honnavar"},
    {"time": "20:00", "to": "Nevilgona"},
]

KUMTA_KIMANI_SCHEDULE = [
    {"time": "06:45", "to": "Kumta - Kimani - Bargi"},
    {"time": "07:15", "to": "Kumta - Kodkani - Dakki"},
    {"time": "07:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "08:00", "to": "Kumta - Kimani"},
    {"time": "08:20", "to": "Kumta - Betkuli"},
    {"time": "08:45", "to": "Kumta - Kimani - Bargi"},
    {"time": "09:45", "to": "Kumta - Kimani - Bargi"},
    {"time": "10:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "11:15", "to": "Kumta - Kimani - Bargi"},
    {"time": "12:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "13:15", "to": "Kumta - Kimani"},
    {"time": "13:45", "to": "Kumta - Kimani - Bargi"},
    {"time": "14:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "15:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "16:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "16:30", "to": "Kumta - Betkuli"},
    {"time": "17:30", "to": "Kumta - Kimani - Bargi"},
    {"time": "19:15", "to": "Kumta - Kimani - Bargi"},
    {"time": "07:30", "to": "Kumta - Angadibail"},
    {"time": "08:00", "to": "Kumta - Divgi"},
    {"time": "17:15", "to": "Kumta - Kimani"},
]

KUMTA_KATAGAL_SCHEDULE = [
    {"time": "07:30", "to": "Kumta - Malavalli"},
    {"time": "07:30", "to": "Kumta - Brahmoor"},
    {"time": "07:45", "to": "Kumta - Khandagar"},
    {"time": "07:45", "to": "Kumta - Yalavalli"},
    {"time": "07:45", "to": "Kumta - Yana"},
    {"time": "08:00", "to": "Kumta - Katagal"},
    {"time": "08:15", "to": "Kumta - Hebail"},
    {"time": "09:30", "to": "Kumta - Mastihalla"},
    {"time": "10:00", "to": "Kumta - Malavalli"},
    {"time": "11:15", "to": "Kumta - Hebail"},
    {"time": "12:30", "to": "Kumta - Brahmoor"},
    {"time": "12:30", "to": "Kumta - Yalavalli"},
    {"time": "13:00", "to": "Kumta - Khandagar"},
    {"time": "13:00", "to": "Kumta - Malavalli"},
    {"time": "13:45", "to": "Kumta - Yana"},
    {"time": "14:15", "to": "Kumta - Mastihalla"},
    {"time": "15:45", "to": "Kumta - Malavalli"},   # partial read
    {"time": "16:15", "to": "Kumta - Khandagar"},
    {"time": "16:30", "to": "Kumta - Brahmoor"},
    {"time": "17:00", "to": "Kumta - Malavalli"},   # ~17:00
    {"time": "17:00", "to": "Kumta - Yana"},
    {"time": "17:00", "to": "Kumta - Malavalli"},
    {"time": "17:00", "to": "Kumta - Yalavalli"},
    {"time": "17:00", "to": "Kumta - Hebail"},
    {"time": "19:00", "to": "Kumta - Malavalli"},   # ~19:00
    {"time": "18:15", "to": "Kumta - Mastihalla - Hebail"},
]

# ============================================================
# IMAGE 4: KUMTA BUS STAND — HONNAVAR ROUTE & YELLAPUR ROUTE
# ============================================================
KUMTA_HONNAVAR_SCHEDULE = [
    {"time": "06:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "07:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "07:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "08:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "08:00", "to": "Kumta - Dhareshwar"},
    {"time": "08:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "08:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "08:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "08:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "09:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "09:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "09:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "09:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "10:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "10:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "10:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "10:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "11:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "11:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "11:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "11:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "12:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "12:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "12:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "12:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "13:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "13:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "13:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "14:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "14:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "15:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "15:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "15:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "15:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "16:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "16:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "16:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "16:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "17:15", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "17:45", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "18:30", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "19:00", "to": "Kumta - Honnavar - Bhatkal"},
    {"time": "19:30", "to": "Kumta - Honnavar"},
]

KUMTA_YELLAPUR_SCHEDULE = [
    {"time": "01:15", "to": "Mangaluru - Belagavi (Rajhansa)"},
    {"time": "06:00", "to": "Mangaluru - Koppal"},
    {"time": "06:00", "to": "Mangaluru - Gajendragad"},
    {"time": "06:00", "to": "Honnavar - Athani"},
    {"time": "08:00", "to": "Kumta - Miraj"},
    {"time": "08:50", "to": "Bhatkal - Kolhapur"},
    {"time": "09:30", "to": "Udupi - Belagavi"},
    {"time": "12:00", "to": "Dharmasthala - Hubballi"},
    {"time": "13:15", "to": "Idagunji - Hubballi"},
    {"time": "13:30", "to": "Honnavar - Dandeli"},
    {"time": "13:30", "to": "Dharmasthala - Hubballi"},
    {"time": "14:15", "to": "Dharmasthala - Bailhongal"},
    {"time": "15:30", "to": "Bhatkal - Hubballi"},
    {"time": "16:30", "to": "Mangaluru - Mumbai (Airavat)"},
    {"time": "17:30", "to": "Mangaluru - Belagavi"},
    {"time": "18:00", "to": "Dharmasthala - Hubballi"},
    {"time": "19:00", "to": "Mangaluru - Belagavi"},
    {"time": "19:00", "to": "Mangaluru - Hyderabad (Flyover)"},
    {"time": "19:30", "to": "Mangaluru - Kalburgi"},
    {"time": "19:45", "to": "Mangaluru - Pune (Sleeper)"},
    {"time": "20:30", "to": "Mangaluru - Raichur"},
    {"time": "21:45", "to": "Mangaluru - Koppal"},
    {"time": "22:30", "to": "Mangaluru - Koppal"},
    {"time": "22:30", "to": "Mangaluru - Jamakhandi (Rajhansa)"},
    {"time": "22:45", "to": "Mangaluru - Vijayapura (Rajhansa)"},
]

# ============================================================
# IMAGE 5: KUMTA BUS STAND — GOKARNA ROUTE, MADANGERI & BENGALURU ROUTES
# ============================================================
KUMTA_GOKARNA_SCHEDULE = [
    "07:00","07:05","07:15","07:15","07:30","07:45","08:00","08:30","08:45",
    "09:00","09:15","09:30","09:45","10:00","10:15","10:30","11:00","11:15",
    "11:30","11:45","12:00","12:15","12:30","12:45","13:00","13:15","13:30",
    "14:00","14:05","14:15","14:15","14:30","14:45","15:00","15:30","15:45",
    "16:00","16:15","16:30","17:00","17:15","17:30","17:45","18:00","18:30",
    "19:00","19:15","19:30","20:00",
]
# Special Gokarna services (Vegadutha, Mysuru, Sleeper, KRSRTC)
KUMTA_GOKARNA_SPECIAL = [
    {"time": "07:15", "service": "Mantralaya - Gokarna (Vegadutha)"},
    {"time": "14:30", "service": "Subrahmanya - Gokarna (Vegadutha)"},
    {"time": "17:45", "service": "Kumta - Gokarna (Sleeper)"},
    {"time": "18:00", "service": "Mysuru - Gokarna (Mysuru)"},
    {"time": "20:00", "service": "Subrahmanya - Gokarna (K.R.S.R.T.C)"},
    {"time": "16:00", "service": "Subrahmanya - Gokarna (Vegadutha)"},
]

KUMTA_MADANGERI_SCHEDULE = [
    {"time": "07:30", "to": "Bengaluru - Gokarna (Sleeper)"},
    {"time": "07:15", "to": "Chintamani - Gokarna (Rajhansa)"},
    {"time": "08:15", "to": "Bengaluru - Gokarna (Express)"},
    {"time": "08:45", "to": "Bengaluru - Gokarna (Express)"},
    {"time": "06:45", "to": "Karwar - Gokarna - Karwar (Sleeper)"},
    {"time": "07:00", "to": "Bengaluru - Panaji"},
]

KUMTA_BENGALURU_SPECIAL = [
    {"time": "07:05", "to": "Ankola - Davanagere"},
    {"time": "07:15", "to": "Kumta - Bengaluru"},
    {"time": "10:15", "to": "Karwar - Sogal - Chikmagalur"},
    {"time": "12:45", "to": "Karwar - Wadavati"},
    {"time": "15:00", "to": "Ankola - Sagara"},
    {"time": "18:00", "to": "Ankola - Bengaluru (Rajhansa)"},
    {"time": "19:45", "to": "Panaji - Bengaluru (Volvo)"},
    {"time": "20:00", "to": "Gokarna - Bengaluru (Volvo)"},
    {"time": "20:15", "to": "Gokarna - Bengaluru (Volvo)"},
    {"time": "20:00", "to": "Karwar - Bengaluru (Volvo)"},
    {"time": "21:00", "to": "Gokarna - Bengaluru (Volvo)"},
    {"time": "21:00", "to": "Gokarna - Bengaluru - Karwar - Bengaluru (Sleeper)"},
    {"time": "21:45", "to": "Panaji - Mysuru"},
]

# ============================================================
# IMAGE 6: KUMTA BUS STAND — SIDDAPURA ROUTE (44 TOTAL BUSES)
# ============================================================
KUMTA_SIDDAPURA_SCHEDULE = [
    {"time": "07:00", "to": "Siddapura"},
    {"time": "07:00", "to": "Honnavar (Kadniru)"},
    {"time": "07:00", "to": "Konare"},
    {"time": "07:00", "to": "Urakeri"},
    {"time": "07:00", "to": "Ulluramata"},
    {"time": "07:00", "to": "Konalli"},
    {"time": "07:15", "to": "Kadiru"},
    {"time": "07:30", "to": "Honnavar (Hebbanakeri)"},
    {"time": "08:00", "to": "Bangane"},
    {"time": "08:10", "to": "Alavalli"},
    {"time": "08:15", "to": "Bogribail"},
    {"time": "08:30", "to": "Siddapura"},
    {"time": "08:45", "to": "Urakeri"},
    {"time": "09:00", "to": "Kadatoka"},
    {"time": "09:15", "to": "Bogribail"},
    {"time": "09:45", "to": "Konalli"},
    {"time": "09:45", "to": "Siddapura"},
    {"time": "10:00", "to": "Karkimakki"},
    {"time": "10:00", "to": "Bogribail"},
    {"time": "11:00", "to": "Konalli"},
    {"time": "11:00", "to": "Urakeri"},
    {"time": "12:00", "to": "Bogribail"},
    {"time": "12:15", "to": "Urakeri"},
    {"time": "13:00", "to": "Siddapura"},
    {"time": "13:00", "to": "Bogribail"},
    {"time": "13:30", "to": "Bogribail"},
    {"time": "14:00", "to": "Konalli"},
    {"time": "14:00", "to": "Siddapura"},
    {"time": "14:45", "to": "Urakeri"},
    {"time": "15:00", "to": "Bangane"},
    {"time": "15:00", "to": "Konare"},
    {"time": "15:45", "to": "Konalli"},
    {"time": "15:30", "to": "Honnavar (Kadiru)"},
    {"time": "15:45", "to": "Alavalli"},
    {"time": "15:45", "to": "Ulluramata"},
    {"time": "15:45", "to": "Honnavar (Hebbanakeri)"},
    {"time": "16:30", "to": "Kumta"},
    {"time": "16:45", "to": "Urakeri"},
    {"time": "16:45", "to": "Karkimakki"},
    {"time": "17:00", "to": "Siddapura"},
    {"time": "17:15", "to": "Konalli"},
    {"time": "17:30", "to": "Bogribail"},
    {"time": "17:30", "to": "Ulluramata"},
    {"time": "18:00", "to": "Badala"},
    {"time": "18:30", "to": "Bogribail"},
    {"time": "19:30", "to": "Bogribail"},
]  # Total buses: 44 (per timetable board)

# ============================================================
# IMAGE 7: INTER-REGIONAL ROUTES (Karwar, Panaji, Madgaon, Dandeli)
# ============================================================
INTERREGIONAL_SCHEDULE = [
    {"from": "Badravathi",        "to": "Karwar",           "time": "02:30"},
    {"from": "Mysore",            "to": "Panaji",           "time": "02:45"},
    {"from": "Bhatkal",           "to": "Madgaon",          "time": "07:45"},
    {"from": "Honnavar - Kumta",  "to": "Panaji",           "time": "08:30"},
    {"from": "Honnavar-Kumta-Karwar", "to": "Panaji",       "time": "09:45"},
    {"from": "Bhatkal",           "to": "Madgaon",          "time": "10:20"},
    {"from": "Honnavar",          "to": "Karwar",           "time": "10:45"},
    {"from": "Bhatkal",           "to": "Madgaon",          "time": "11:05"},
    {"from": "Udupi",             "to": "Karwar - Belagavi","time": "11:30"},
    {"from": "Shivamogga",        "to": "Madgaon",          "time": "12:30"},
    {"from": "Sagar",             "to": "Panaji",           "time": "12:30"},
    {"from": "Puttur",            "to": "Panaji",           "time": "13:15"},
    {"from": "Mangalore",         "to": "Kurla - Belagavi", "time": "13:30"},
    {"from": "Honnavar - Karwar", "to": "Dandeli",          "time": "14:30"},
    {"from": "Chikkamagaluru",    "to": "Karwar",           "time": "14:45"},
    {"from": "Bhatkal",           "to": "Panaji",           "time": "15:00"},
    {"from": "Subrahmanya",       "to": "Karwar",           "time": "15:10"},
    {"from": "Chikkamagaluru",    "to": "Karwar",           "time": "16:05"},
    {"from": "Subrahmanya",       "to": "Karwar",           "time": "16:35"},
    {"from": "Dharmasthala",      "to": "Karwar",           "time": "16:45"},
    {"from": "Davangere",         "to": "Karwar",           "time": "17:00"},
    {"from": "Manipal",           "to": "Karwar",           "time": "17:15"},
    {"from": "Honnavar",          "to": "Ankola",           "time": "17:20"},
    {"from": "Bhatkal",           "to": "Karwar",           "time": "18:00"},
    {"from": "Subrahmanya",       "to": "Karwar",           "time": "19:15"},
    {"from": "Mangalore",         "to": "Karwar via Udupi", "time": "20:15"},
]

# ============================================================
# IMAGE 8: KUMTA TO ANKOLA / KARWAR ROUTE TIMETABLE
# ============================================================
KUMTA_ANKOLA_KARWAR_SCHEDULE = [
    {"time": "06:00", "from": "Kumta", "to": "Karwar"},
    {"time": "06:30", "from": "Kumta", "to": "Kolhapur"},
    {"time": "07:00", "from": "Kumta", "to": "Vasco"},
    {"time": "07:30", "from": "Kumta", "to": "Karwar"},
    {"time": "08:00", "from": "Kumta", "to": "Karwar"},
    {"time": "09:00", "from": "Kumta", "to": "Karwar"},
    {"time": "09:15", "from": "Kumta", "to": "Karwar"},
    {"time": "09:30", "from": "Kumta", "to": "Karwar"},
    {"time": "10:00", "from": "Kumta", "to": "Karwar"},
    {"time": "10:10", "from": "Kumta", "to": "Karwar"},
    {"time": "10:30", "from": "Kumta", "to": "Karwar"},
    {"time": "10:40", "from": "Kumta", "to": "Karwar"},
    {"time": "11:15", "from": "Kumta", "to": "Karwar"},
    {"time": "11:45", "from": "Kumta", "to": "Karwar"},
    {"time": "12:00", "from": "Kumta", "to": "Karwar"},
    {"time": "12:45", "from": "Kumta", "to": "Karwar"},
    {"time": "13:00", "from": "Kumta", "to": "Karwar"},
    {"time": "14:00", "from": "Kumta", "to": "Karwar"},
    {"time": "14:15", "from": "Kumta", "to": "Karwar"},
    {"time": "15:35", "from": "Kumta", "to": "Karwar"},
    {"time": "16:15", "from": "Kumta", "to": "Karwar"},
    {"time": "16:30", "from": "Kumta", "to": "Ankola"},
    {"time": "17:30", "from": "Kumta", "to": "Karwar"},
    {"time": "17:45", "from": "Kumta", "to": "Ankola"},
    {"time": "18:15", "from": "Kumta", "to": "Ankola"},
    {"time": "18:30", "from": "Kumta", "to": "Ankola"},
]

# ============================================================
# MASTER CONSOLIDATED TIMETABLE STRUCTURE
# ============================================================
OFFICIAL_TIMETABLES = {
    "Gokarna_NWKSRTC_Stand": {
        "title": "Gokarna NWKSRTC Bus Stand — Timings from Gokarna",
        "phone": "08386-256233",
        "origin": "Gokarna",
        "total_services": len(GOKARNA_STAND_SCHEDULE),
        "schedules": GOKARNA_STAND_SCHEDULE,
    },
    "Kumta_Hegade": {
        "title": "Kumta Bus Stand — To Hegade",
        "origin": "Kumta",
        "destination": "Hegade",
        "total_services": len(KUMTA_HEGADE_SCHEDULE),
        "departure_times": KUMTA_HEGADE_SCHEDULE,
    },
    "Kumta_Aghanashini": {
        "title": "Kumta Bus Stand — To Aghanashini",
        "origin": "Kumta",
        "destination": "Aghanashini",
        "total_services": len(KUMTA_AGHANASHINI_SCHEDULE),
        "departure_times": KUMTA_AGHANASHINI_SCHEDULE,
    },
    "Kumta_Vanalli": {
        "title": "Kumta Bus Stand — To Vanalli",
        "origin": "Kumta",
        "destination": "Vanalli",
        "total_services": len(KUMTA_VANALLI_SCHEDULE),
        "departure_times": KUMTA_VANALLI_SCHEDULE,
    },
    "Kumta_Moslesala": {
        "title": "Kumta Bus Stand — To Moslesala",
        "origin": "Kumta",
        "destination": "Moslesala",
        "total_services": len(KUMTA_MOSLESALA_SCHEDULE),
        "departure_times": KUMTA_MOSLESALA_SCHEDULE,
    },
    "Kumta_Kagal": {
        "title": "Kumta Bus Stand — To Kagal",
        "origin": "Kumta",
        "destination": "Kagal",
        "total_services": len(KUMTA_KAGAL_SCHEDULE),
        "departure_times": KUMTA_KAGAL_SCHEDULE,
    },
    "Kumta_Masur": {
        "title": "Kumta Bus Stand — To Masur",
        "origin": "Kumta",
        "destination": "Masur",
        "total_services": len(KUMTA_MASUR_SCHEDULE),
        "departure_times": KUMTA_MASUR_SCHEDULE,
    },
    "Kumta_Chippihakla": {
        "title": "Kumta Bus Stand — Chippihakla Route",
        "origin": "Kumta",
        "total_services": len(KUMTA_CHIPPIHAKLA_SCHEDULE),
        "schedules": KUMTA_CHIPPIHAKLA_SCHEDULE,
    },
    "Kumta_Kimani": {
        "title": "Kumta Bus Stand — Kimani Route",
        "origin": "Kumta",
        "total_services": len(KUMTA_KIMANI_SCHEDULE),
        "schedules": KUMTA_KIMANI_SCHEDULE,
    },
    "Kumta_Katagal": {
        "title": "Kumta Bus Stand — Katagal Route",
        "origin": "Kumta",
        "total_services": len(KUMTA_KATAGAL_SCHEDULE),
        "schedules": KUMTA_KATAGAL_SCHEDULE,
    },
    "Kumta_Honnavar": {
        "title": "Kumta Bus Stand — Honnavar Route",
        "origin": "Kumta",
        "primary_destination": "Honnavar / Bhatkal",
        "total_services": len(KUMTA_HONNAVAR_SCHEDULE),
        "schedules": KUMTA_HONNAVAR_SCHEDULE,
    },
    "Kumta_Yellapur": {
        "title": "Kumta Bus Stand — Yellapur / Long-Distance Route",
        "origin": "Kumta",
        "total_services": len(KUMTA_YELLAPUR_SCHEDULE),
        "schedules": KUMTA_YELLAPUR_SCHEDULE,
    },
    "Kumta_Gokarna": {
        "title": "Kumta Bus Stand — Gokarna Route",
        "origin": "Kumta",
        "destination": "Gokarna",
        "total_services": len(KUMTA_GOKARNA_SCHEDULE),
        "departure_times": KUMTA_GOKARNA_SCHEDULE,
        "special_services": KUMTA_GOKARNA_SPECIAL,
    },
    "Kumta_Madangeri": {
        "title": "Kumta Bus Stand — Madangeri Route (Special)",
        "origin": "Various",
        "destination": "Gokarna / Karwar / Panaji",
        "total_services": len(KUMTA_MADANGERI_SCHEDULE),
        "schedules": KUMTA_MADANGERI_SCHEDULE,
    },
    "Kumta_Bengaluru_Special": {
        "title": "Shivamogga / Bengaluru Route Timetable (Special)",
        "note": "Volvo / Rajhansa / Airavat services",
        "total_services": len(KUMTA_BENGALURU_SPECIAL),
        "schedules": KUMTA_BENGALURU_SPECIAL,
    },
    "Kumta_Siddapura": {
        "title": "Kumta Bus Stand — Siddapura Route",
        "origin": "Kumta",
        "total_buses": 44,
        "total_services": len(KUMTA_SIDDAPURA_SCHEDULE),
        "note": "Timings subject to change. Please confirm with KSRTC enquiry.",
        "schedules": KUMTA_SIDDAPURA_SCHEDULE,
    },
    "Interregional_Karwar_Panaji": {
        "title": "Inter-Regional Routes (Karwar / Panaji / Madgaon / Dandeli / Ankola)",
        "total_services": len(INTERREGIONAL_SCHEDULE),
        "schedules": INTERREGIONAL_SCHEDULE,
    },
    "Kumta_Ankola_Karwar": {
        "title": "Kumta to Ankola / Karwar Route Timetable",
        "source": "Kumta Bus Stand (Kumta Only)",
        "origin": "Kumta",
        "total_services": len(KUMTA_ANKOLA_KARWAR_SCHEDULE),
        "schedules": KUMTA_ANKOLA_KARWAR_SCHEDULE,
    },
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_all_routes() -> List[str]:
    """Return list of all route keys."""
    return list(OFFICIAL_TIMETABLES.keys())


def get_schedule(route_key: str) -> Dict:
    """Return timetable dict for a given route key."""
    return OFFICIAL_TIMETABLES.get(route_key, {})


def get_next_departure(route_key: str, current_time_hhmm: str) -> Dict[str, Any]:
    """
    Given current time as 'HH:MM', return the next scheduled departure
    for the given route (from OFFICIAL_TIMETABLES).
    """
    tbl = OFFICIAL_TIMETABLES.get(route_key, {})
    schedules = tbl.get("schedules") or []
    dep_times = tbl.get("departure_times") or []

    times = []
    if schedules:
        for s in schedules:
            t = s.get("time") if isinstance(s, dict) else s
            if t:
                times.append(t)
    elif dep_times:
        times = dep_times

    if not times:
        return {"route": route_key, "next_departure": None, "message": "No schedule data"}

    cur_h, cur_m = map(int, current_time_hhmm.split(":"))
    cur_minutes = cur_h * 60 + cur_m

    upcoming = []
    for t in sorted(set(times)):
        h, m = map(int, t.split(":"))
        total = h * 60 + m
        if total >= cur_minutes:
            upcoming.append(t)

    if upcoming:
        next_dep = upcoming[0]
        h, m = map(int, next_dep.split(":"))
        wait = (h * 60 + m) - cur_minutes
        return {
            "route": route_key,
            "next_departure": next_dep,
            "wait_minutes": wait,
            "is_tomorrow": False,
            "total_upcoming_today": len(upcoming),
            "upcoming_list": upcoming[:6],
        }
    else:
        sorted_times = sorted(set(times))
        first_dep = sorted_times[0] if sorted_times else None
        wait = 10
        if first_dep:
            h, m = map(int, first_dep.split(":"))
            wait = (24 * 60 - cur_minutes) + (h * 60 + m)
        return {
            "route": route_key,
            "next_departure": f"{first_dep} (Tomorrow)" if first_dep else None,
            "wait_minutes": wait,
            "is_tomorrow": True,
            "message": "Next service tomorrow morning",
            "upcoming_list": sorted_times[:6],
        }


def get_route_summary() -> List[Dict]:
    """
    Return a summary list of all routes with service counts.
    """
    summary = []
    for key, data in OFFICIAL_TIMETABLES.items():
        origin = data.get("origin", "Kumta")
        dest = (data.get("destination") or
                data.get("primary_destination") or
                data.get("title", key))
        total = data.get("total_services", 0)
        summary.append({
            "route_key": key,
            "title": data.get("title", key),
            "origin": origin,
            "destination": dest,
            "total_services": total,
        })
    return summary


def flatten_all_departures() -> List[Dict]:
    """
    Flatten every schedule entry into a uniform list of dicts with keys:
    route_key, origin, destination, departure_time, service_type
    """
    rows = []
    for key, data in OFFICIAL_TIMETABLES.items():
        origin = data.get("origin", "Kumta")
        schedules = data.get("schedules") or []
        dep_times = data.get("departure_times") or []

        if schedules:
            for s in schedules:
                if isinstance(s, dict):
                    dest = (s.get("destination") or s.get("to") or
                            s.get("service") or data.get("destination", ""))
                    stype = s.get("type") or s.get("service_type") or "Ordinary"
                    rows.append({
                        "route_key": key,
                        "origin": origin,
                        "destination": dest,
                        "departure_time": s.get("time", ""),
                        "service_type": stype,
                    })
                else:
                    rows.append({
                        "route_key": key,
                        "origin": origin,
                        "destination": data.get("destination", ""),
                        "departure_time": s,
                        "service_type": "Ordinary",
                    })
        for t in dep_times:
            rows.append({
                "route_key": key,
                "origin": origin,
                "destination": data.get("destination", ""),
                "departure_time": t,
                "service_type": "Ordinary",
            })
    return rows


def get_all_stops() -> List[str]:
    """Return unique stop/destination names across all timetables."""
    stops = set()
    for row in flatten_all_departures():
        stops.add(row["origin"])
        stops.add(row["destination"])
    stops.discard("")
    return sorted(stops)


# Backward-compatibility alias used by app.py
get_all_routes_summary = get_route_summary


if __name__ == "__main__":
    print("=" * 60)
    print("NWKRTC / KSRTC Uttara Kannada — Official Timetable Summary")
    print("=" * 60)
    for s in get_route_summary():
        print(f"  [{s['route_key']}]  {s['total_services']} services  |  {s['origin']} → {s['destination']}")
    print(f"\nTotal unique stops: {len(get_all_stops())}")
    print(f"Total flattened departures: {len(flatten_all_departures())}")
    print("\nSample — Next Gokarna departures after 09:00:")
    nd = get_next_departure("Gokarna_NWKSRTC_Stand", "09:00")
    print(f"  {nd}")
    print("\nSample — Next Kumta→Karwar after 11:00:")
    nd2 = get_next_departure("Kumta_Ankola_Karwar", "11:00")
    print(f"  {nd2}")
    print("\nSample — Next Siddapura bus after 14:00:")
    nd3 = get_next_departure("Kumta_Siddapura", "14:00")
    print(f"  {nd3}")
    print("\nAll stops:", get_all_stops()[:20], "...")
