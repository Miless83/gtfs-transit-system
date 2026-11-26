"""
Teacher Mobile UI/UX Mockup – minimalist Apple/Linear/Uber Transit aesthetic
Canvas: 820 × 1480 px  |  Palette matches student minimalist mockup
"""
import sys
sys.path.insert(0, r"D:\site_packages")

from PIL import Image, ImageDraw, ImageFont
import os

# ── Palette ──────────────────────────────────────────────────────────────────
BG          = (249, 250, 251)
CARD        = (255, 255, 255)
BORDER      = (229, 231, 235)
TEXT1       = (17,  24,  39)
TEXT2       = (107, 114, 128)
ACCENT      = (37,  99,  235)
ACCENT_SOFT = (239, 246, 255)
AMBER_BG    = (254, 243, 199)
AMBER_FG    = (146,  64,  14)
GREEN_BG    = (220, 252, 231)
GREEN_FG    = (22,  101,  52)
BLUE_BG     = (219, 234, 254)
BLUE_FG     = (30,  64,  175)
RED_BG      = (254, 226, 226)
RED_FG      = (153,  27,  27)
DIVIDER     = (243, 244, 246)
NAV_BG      = (255, 255, 255)
PHONE_FRAME = (24,  24,  27)

W, H = 820, 1480

# ── Font helpers ──────────────────────────────────────────────────────────────
FONT_DIR = r"C:\Windows\Fonts"
def font(name, size):
    for f in [name, "segoeui.ttf", "arial.ttf"]:
        try:
            return ImageFont.truetype(os.path.join(FONT_DIR, f), size)
        except Exception:
            pass
    return ImageFont.load_default()

F_BOLD   = "segoeuib.ttf"
F_REG    = "segoeui.ttf"
F_LIGHT  = "segoeuil.ttf"

def txt_w(draw, text, fnt):
    bb = draw.textbbox((0, 0), text, font=fnt)
    return bb[2] - bb[0]

def txt_h(draw, text, fnt):
    bb = draw.textbbox((0, 0), text, font=fnt)
    return bb[3] - bb[1]

# ── Drawing helpers ───────────────────────────────────────────────────────────
def rrect(draw, x1, y1, x2, y2, r=14, fill=CARD, outline=BORDER, width=1):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=r, fill=fill,
                           outline=outline, width=width)

def pill(draw, x, y, label, bg, fg, fnt, pad_x=14, pad_y=5):
    tw = txt_w(draw, label, fnt)
    th = txt_h(draw, label, fnt)
    rx2 = x + tw + pad_x * 2
    ry2 = y + th + pad_y * 2
    draw.rounded_rectangle([x, y, rx2, ry2], radius=20, fill=bg)
    draw.text((x + pad_x, y + pad_y), label, font=fnt, fill=fg)
    return rx2

def center_text(draw, text, fnt, y, fill, width=W):
    draw.text(((width - txt_w(draw, text, fnt)) // 2, y), text, font=fnt, fill=fill)

# ── Canvas ────────────────────────────────────────────────────────────────────
img  = Image.new("RGB", (W, H), BG)
draw = ImageDraw.Draw(img)

# ── Phone frame ───────────────────────────────────────────────────────────────
FRAME_X, FRAME_Y = 20, 20
FRAME_W, FRAME_H = W - 40, H - 40
draw.rounded_rectangle(
    [FRAME_X, FRAME_Y, FRAME_X + FRAME_W, FRAME_Y + FRAME_H],
    radius=52, fill=PHONE_FRAME)

# Screen inset
SCR_X, SCR_Y = 36, 36
SCR_W, SCR_H = W - 72, H - 72
draw.rounded_rectangle(
    [SCR_X, SCR_Y, SCR_X + SCR_W, SCR_Y + SCR_H],
    radius=40, fill=BG)

# Dynamic Island pill
island_w, island_h = 130, 32
island_x = (W - island_w) // 2
draw.rounded_rectangle(
    [island_x, SCR_Y + 14, island_x + island_w, SCR_Y + 14 + island_h],
    radius=16, fill=PHONE_FRAME)

CX = SCR_X          # content left
CW = SCR_W          # content width
MX = CX + 24        # margin left
MW = CW - 48        # margin width

# ── Status bar ────────────────────────────────────────────────────────────────
SB_Y = SCR_Y + 60
draw.text((MX, SB_Y),       "9:41",  font=font(F_BOLD, 18),  fill=TEXT1)
draw.text((MX + MW - 60, SB_Y), "●●●",  font=font(F_REG,  14), fill=TEXT2)

# ── App header ────────────────────────────────────────────────────────────────
HDR_Y = SB_Y + 32
draw.text((MX, HDR_Y), "Campus Radar", font=font(F_BOLD, 26), fill=TEXT1)

# live green dot + "Live" badge
dot_x = MX + MW - 68
dot_y = HDR_Y + 8
draw.ellipse([dot_x, dot_y, dot_x + 10, dot_y + 10], fill=(34, 197, 94))
draw.text((dot_x + 14, dot_y - 1), "Live", font=font(F_BOLD, 13), fill=(22, 163, 74))

# subtitle
draw.text((MX, HDR_Y + 36), "Prof. K. R. Nayak  ·  Civil Dept",
          font=font(F_REG, 15), fill=TEXT2)

# ── KPI strip ─────────────────────────────────────────────────────────────────
KPI_Y = HDR_Y + 90
kpi_data = [
    ("28", "Reached",  GREEN_FG),
    ("11", "Onboard",  BLUE_FG),
    ("2",  "Waiting",  AMBER_FG),
    ("1",  "Incident", RED_FG),
]
kpi_w = MW // 4
for i, (num, label, color) in enumerate(kpi_data):
    kx = MX + i * kpi_w
    # vertical divider
    if i > 0:
        draw.line([(kx, KPI_Y + 4), (kx, KPI_Y + 54)], fill=BORDER, width=1)
    draw.text((kx + kpi_w//2 - txt_w(draw, num, font(F_BOLD, 24))//2, KPI_Y + 2),
              num,   font=font(F_BOLD, 24), fill=color)
    draw.text((kx + kpi_w//2 - txt_w(draw, label, font(F_REG, 12))//2, KPI_Y + 34),
              label, font=font(F_REG, 12), fill=TEXT2)

# divider line under KPIs
draw.line([(MX, KPI_Y + 64), (MX + MW, KPI_Y + 64)], fill=BORDER, width=1)

# ── USN Search bar ────────────────────────────────────────────────────────────
SRCH_Y = KPI_Y + 84
rrect(draw, MX, SRCH_Y, MX + MW, SRCH_Y + 46, r=12,
      fill=(247, 248, 250), outline=BORDER, width=1)
draw.text((MX + 48, SRCH_Y + 13),
          "Search student USN or name…",
          font=font(F_REG, 15), fill=(156, 163, 175))
# search icon placeholder
draw.ellipse([MX + 15, SRCH_Y + 14, MX + 32, SRCH_Y + 31], outline=TEXT2, width=2)
draw.line([(MX + 30, SRCH_Y + 29), (MX + 36, SRCH_Y + 35)], fill=TEXT2, width=2)

# ── Section label ─────────────────────────────────────────────────────────────
SEC1_Y = SRCH_Y + 64
draw.text((MX, SEC1_Y), "Student Spotlight", font=font(F_BOLD, 14), fill=TEXT2)

# ── Isolated student card ─────────────────────────────────────────────────────
CARD1_Y = SEC1_Y + 24
rrect(draw, MX, CARD1_Y, MX + MW, CARD1_Y + 148, r=16,
      fill=CARD, outline=BORDER, width=1)

# avatar circle
AVT_X = MX + 20
AVT_Y = CARD1_Y + 20
draw.ellipse([AVT_X, AVT_Y, AVT_X + 54, AVT_Y + 54],
             fill=ACCENT_SOFT, outline=ACCENT, width=2)
# initials
draw.text((AVT_X + 10, AVT_Y + 13), "AH", font=font(F_BOLD, 20), fill=ACCENT)

# name + usn
NX = AVT_X + 68
draw.text((NX, CARD1_Y + 20), "Aditya Hegde",   font=font(F_BOLD, 18), fill=TEXT1)
draw.text((NX, CARD1_Y + 44), "USN  4VP22CS014", font=font(F_REG,  13), fill=TEXT2)

# status pill (top-right of card)
pill(draw, MX + MW - 100, CARD1_Y + 20,
     "Onboard", BLUE_BG, BLUE_FG, font(F_BOLD, 12))

# delay badge
pill(draw, NX, CARD1_Y + 68, "+25 min delay", AMBER_BG, AMBER_FG, font(F_BOLD, 12))

# location row
LOC_Y = CARD1_Y + 104
draw.text((MX + 20, LOC_Y),
          "📍  Near Kumta Bus Stop  ·  Bus KA-22-A 4512",
          font=font(F_REG, 13), fill=TEXT2)

# "Issue Late Pass" button
BTN_Y = CARD1_Y + 166
rrect(draw, MX, BTN_Y, MX + MW, BTN_Y + 48, r=12,
      fill=TEXT1, outline=TEXT1)
btn_label = "Issue Late Attendance Pass"
draw.text(((W - txt_w(draw, btn_label, font(F_BOLD, 15))) // 2, BTN_Y + 14),
          btn_label, font=font(F_BOLD, 15), fill=(255, 255, 255))

# ── All Students section ──────────────────────────────────────────────────────
SEC2_Y = BTN_Y + 72
draw.text((MX, SEC2_Y), "All Students", font=font(F_BOLD, 14), fill=TEXT2)
draw.text((MX + MW - 44, SEC2_Y), "See all", font=font(F_REG, 13), fill=ACCENT)

students = [
    ("SN", "Sneha Naik",     "4VP22CS022", "Reached",  "+0 min",   GREEN_BG,  GREEN_FG,  CARD),
    ("RB", "Rahul Bhat",     "4VP22CS031", "Onboard",  "+18 min",  BLUE_BG,   BLUE_FG,   CARD),
    ("PG", "Pooja Gaonkar",  "4VP22CS008", "Waiting",  "+32 min",  AMBER_BG,  AMBER_FG,  CARD),
    ("KS", "Kiran Shetty",   "4VP22CS019", "Reached",  "+0 min",   GREEN_BG,  GREEN_FG,  CARD),
]

ROW_H   = 86
LIST_Y  = SEC2_Y + 28
# card container
LIST_BOT = LIST_Y + len(students) * ROW_H + 8
rrect(draw, MX, LIST_Y, MX + MW, LIST_BOT, r=16, fill=CARD, outline=BORDER)

for idx, (initials, name, usn, status, delay, sbg, sfg, _) in enumerate(students):
    ry = LIST_Y + idx * ROW_H
    # divider between rows
    if idx > 0:
        draw.line([(MX + 16, ry), (MX + MW - 16, ry)], fill=DIVIDER, width=1)
    # avatar
    ax = MX + 18; ay = ry + 18
    draw.ellipse([ax, ay, ax + 44, ay + 44],
                 fill=(249, 250, 251), outline=BORDER, width=1)
    draw.text((ax + 7, ay + 11), initials, font=font(F_BOLD, 14), fill=ACCENT)
    # name + usn
    draw.text((ax + 54, ry + 16), name, font=font(F_BOLD, 15), fill=TEXT1)
    draw.text((ax + 54, ry + 38), usn,  font=font(F_REG,  12), fill=TEXT2)
    # status pill (right side)
    pill(draw, MX + MW - 115, ry + 16, status, sbg, sfg, font(F_BOLD, 12))
    # delay
    delay_color = AMBER_FG if delay != "+0 min" else GREEN_FG
    delay_lbl = "On time" if delay == "+0 min" else delay
    draw.text((MX + MW - 115, ry + 42), delay_lbl,
              font=font(F_REG, 12), fill=delay_color)

# ── Bus Delay Summary card ────────────────────────────────────────────────────
BCARD_Y = LIST_BOT + 24
rrect(draw, MX, BCARD_Y, MX + MW, BCARD_Y + 88, r=16, fill=CARD, outline=BORDER)
draw.text((MX + 20, BCARD_Y + 14), "Live Bus Delay Summary",
          font=font(F_BOLD, 15), fill=TEXT1)
draw.text((MX + 20, BCARD_Y + 40),
          "Bus KA-22-A 4512  ·  NWKRTC",
          font=font(F_REG, 13), fill=TEXT2)
# delay pills row
px = MX + 20
px = pill(draw, px, BCARD_Y + 60,
          "+25 min avg delay", AMBER_BG, AMBER_FG, font(F_BOLD, 12)) + 10
pill(draw, px, BCARD_Y + 60, "7 students affected",
     (243, 244, 246), TEXT2, font(F_REG, 12))

# ── Bottom Nav bar ────────────────────────────────────────────────────────────
NAV_H   = 72
NAV_Y   = SCR_Y + SCR_H - NAV_H - 4
# frosted bg
draw.rectangle([SCR_X, NAV_Y, SCR_X + SCR_W, SCR_Y + SCR_H], fill=NAV_BG)
draw.line([(SCR_X, NAV_Y), (SCR_X + SCR_W, NAV_Y)], fill=BORDER, width=1)

nav_items = [("Home", False), ("Radar", False), ("Students", True),
             ("Alerts", False), ("Me", False)]
nav_w = SCR_W // len(nav_items)
for i, (label, active) in enumerate(nav_items):
    nx = SCR_X + i * nav_w + nav_w // 2
    color = ACCENT if active else TEXT2
    # dot marker
    if active:
        draw.ellipse([nx - 4, NAV_Y + 10, nx + 4, NAV_Y + 18], fill=ACCENT)
    else:
        draw.ellipse([nx - 4, NAV_Y + 10, nx + 4, NAV_Y + 18], fill=(209, 213, 219))
    draw.text((nx - txt_w(draw, label, font(F_REG, 12)) // 2, NAV_Y + 24),
              label, font=font(F_REG, 12), fill=color)

# Home indicator bar
home_bar_w = 120
draw.rounded_rectangle(
    [(W - home_bar_w) // 2, SCR_Y + SCR_H - 8,
     (W + home_bar_w) // 2, SCR_Y + SCR_H - 2],
    radius=4, fill=PHONE_FRAME)

# ── Save ──────────────────────────────────────────────────────────────────────
OUT = r"D:\gtfs_transit_system\ui_mockup_teacher_mobile_minimalist.png"
img.save(OUT, dpi=(220, 220))
print(f"Saved → {OUT}  ({os.path.getsize(OUT)//1024} KB)")
