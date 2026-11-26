import sys
sys.path.insert(0, r"D:\site_packages")

import os
from PIL import Image, ImageDraw, ImageFont

def get_font(size, bold=False):
    # Try Windows system fonts
    font_paths = [
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\tahomabd.ttf" if bold else "C:\\Windows\\Fonts\\tahoma.ttf"
    ]
    for p in font_paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def draw_rounded_rect(draw, bbox, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=outline, width=width)

# ==============================================================================
# MOCKUP 1: STUDENT MOBILE APP UI/UX
# ==============================================================================
def create_student_mockup(output_path):
    w, h = 900, 1400
    img = Image.new("RGBA", (w, h), (241, 245, 249, 255))
    draw = ImageDraw.Draw(img)

    f_title = get_font(28, bold=True)
    f_sub = get_font(16, bold=False)
    f_card_title = get_font(20, bold=True)
    f_body = get_font(16, bold=False)
    f_small = get_font(13, bold=False)
    f_btn = get_font(16, bold=True)
    f_big_stat = get_font(38, bold=True)

    # Phone Frame Outer Shadow & Body
    phone_x1, phone_y1, phone_x2, phone_y2 = 150, 40, 750, 1340
    # Outer bezel
    draw_rounded_rect(draw, (phone_x1-12, phone_y1-12, phone_x2+12, phone_y2+12), radius=56, fill=(15, 23, 42, 255))
    # Titanium border
    draw_rounded_rect(draw, (phone_x1-4, phone_y1-4, phone_x2+4, phone_y2+4), radius=48, fill=(51, 65, 85, 255))
    # Screen inner background
    draw_rounded_rect(draw, (phone_x1, phone_y1, phone_x2, phone_y2), radius=44, fill=(248, 250, 252, 255))

    # Dynamic Island
    draw_rounded_rect(draw, (380, phone_y1+14, 520, phone_y1+44), radius=15, fill=(15, 23, 42, 255))
    draw.ellipse((500, phone_y1+23, 510, phone_y1+33), fill=(30, 41, 59, 255)) # Camera lens

    # Status Bar
    draw.text((phone_x1+35, phone_y1+22), "08:42", fill=(15, 23, 42, 255), font=get_font(14, bold=True))
    draw.text((phone_x2-85, phone_y1+22), "5G  89%", fill=(15, 23, 42, 255), font=get_font(14, bold=True))

    # App Header Card
    hx1, hy1, hx2, hy2 = phone_x1+20, phone_y1+60, phone_x2-20, phone_y1+155
    draw_rounded_rect(draw, (hx1, hy1, hx2, hy2), radius=20, fill=(30, 58, 138, 255))
    # Header texts
    draw.text((hx1+20, hy1+18), "Campus Transit", fill=(255, 255, 255, 255), font=f_title)
    draw.text((hx1+20, hy1+55), "Live Bus Telemetry & Commute Safety", fill=(191, 219, 254, 255), font=f_small)

    # Student Badge inside header
    draw_rounded_rect(draw, (hx2-230, hy1+20, hx2-15, hy2-20), radius=12, fill=(29, 78, 216, 255))
    draw.text((hx2-218, hy1+28), "Aditya Hegde", fill=(255, 255, 255, 255), font=get_font(14, bold=True))
    draw.text((hx2-218, hy1+48), "USN: 4VP22CS014", fill=(224, 231, 255, 255), font=get_font(12, bold=False))

    # Step 1: Commute Status Selector
    s_y = hy2 + 18
    draw.text((phone_x1+24, s_y), "Step 1: Update Commute Status", fill=(15, 23, 42, 255), font=f_card_title)
    draw.text((phone_x1+24, s_y+26), "Tap to update live position on Teacher Radar:", fill=(100, 116, 139, 255), font=f_small)

    btn_y = s_y + 50
    # 2x2 Action Buttons
    bw, bh = 265, 52
    b1_x1, b1_x2 = phone_x1+22, phone_x1+22+bw
    b2_x1, b2_x2 = phone_x2-22-bw, phone_x2-22

    # Button 1: Waiting
    draw_rounded_rect(draw, (b1_x1, btn_y, b1_x2, btn_y+bh), radius=14, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2)
    draw.text((b1_x1+20, btn_y+16), "⏳ Waiting at Stop", fill=(30, 41, 59, 255), font=f_btn)

    # Button 2: Boarded (Active highlighted)
    draw_rounded_rect(draw, (b2_x1, btn_y, b2_x2, btn_y+bh), radius=14, fill=(37, 99, 235, 255))
    draw.text((b2_x1+20, btn_y+16), "🚌 Onboard Bus ✓", fill=(255, 255, 255, 255), font=f_btn)

    # Button 3: Reached
    draw_rounded_rect(draw, (b1_x1, btn_y+bh+10, b1_x2, btn_y+2*bh+10), radius=14, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2)
    draw.text((b1_x1+20, btn_y+bh+26), "🏫 Reached College", fill=(30, 41, 59, 255), font=f_btn)

    # Button 4: Report Incident
    draw_rounded_rect(draw, (b2_x1, btn_y+bh+10, b2_x2, btn_y+2*bh+10), radius=14, fill=(255, 255, 255, 255), outline=(254, 202, 202, 255), width=2)
    draw.text((b2_x1+20, btn_y+bh+26), "🚨 Bus Breakdown", fill=(220, 38, 38, 255), font=f_btn)

    # Step 2: Hero Live Bus Telemetry Card
    hero_y = btn_y + 2*bh + 30
    hx1, hy1, hx2, hy2 = phone_x1+20, hero_y, phone_x2-20, hero_y+280
    draw_rounded_rect(draw, (hx1, hy1, hx2, hy2), radius=22, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

    # Accent top border
    draw_rounded_rect(draw, (hx1, hy1, hx2, hy1+8), radius=4, fill=(2, 132, 199, 255))

    draw.text((hx1+20, hy1+22), "LIVE BUS RADAR: GOKARNA ➔ KUMTA", fill=(100, 116, 139, 255), font=get_font(12, bold=True))
    draw.text((hx1+20, hy1+46), "KA-47-F-1204 (Express)", fill=(15, 23, 42, 255), font=f_card_title)

    # Big countdown time
    draw.text((hx1+20, hy1+80), "~8 mins", fill=(2, 132, 199, 255), font=f_big_stat)
    draw.text((hx1+20, hy1+130), "Estimated Arrival at Stop: 08:50 AM", fill=(51, 65, 85, 255), font=f_sub)

    # Distance & Speed row
    draw_rounded_rect(draw, (hx1+20, hy1+165, hx2-20, hy1+205), radius=10, fill=(241, 245, 249, 255))
    draw.text((hx1+32, hy1+176), "📍 4.2 km away", fill=(30, 41, 59, 255), font=get_font(14, bold=True))
    draw.text((hx1+180, hy1+176), "⚡ Speed: 41.5 km/h", fill=(30, 41, 59, 255), font=get_font(14, bold=True))
    draw.text((hx1+360, hy1+176), "🛣️ NH-66 Corridor", fill=(30, 41, 59, 255), font=get_font(14, bold=True))

    # Delay / Lateness Status Pill
    draw_rounded_rect(draw, (hx1+20, hy1+218, hx2-20, hy1+262), radius=12, fill=(254, 243, 199, 255), outline=(252, 211, 77, 255), width=2)
    draw.text((hx1+32, hy1+230), "⚠️ Bus Delay: +15 mins  •  Student Status: Late for 1st Period", fill=(146, 64, 14, 255), font=get_font(14, bold=True))

    # Map Preview Graphic
    map_y = hy2 + 20
    mx1, my1, mx2, my2 = phone_x1+20, map_y, phone_x2-20, map_y+160
    draw_rounded_rect(draw, (mx1, my1, mx2, my2), radius=18, fill=(224, 242, 254, 255), outline=(186, 230, 253, 255), width=2)

    # Draw curvy road lines
    draw.line([(mx1+40, my1+130), (mx1+140, my1+100), (mx1+260, my1+70), (mx1+380, my1+85), (mx1+520, my1+30)], fill=(37, 99, 235, 255), width=7)
    # Bus icon indicator
    draw.ellipse((mx1+248, my1+58, mx1+272, my1+82), fill=(30, 58, 138, 255), outline=(255, 255, 255, 255), width=3)
    draw.text((mx1+282, my1+62), "🚌 Bus KA-47-F-1204", fill=(30, 58, 138, 255), font=get_font(13, bold=True))

    # Student Boarding Stop pin
    draw.ellipse((mx1+370, my1+75, mx1+390, my1+95), fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=2)
    draw.text((mx1+398, my1+78), "📍 Gokarna Cross", fill=(185, 28, 28, 255), font=get_font(13, bold=True))

    # Proactive Multi-modal Alternative Transfer Card
    alt_y = my2 + 18
    ax1, ay1, ax2, ay2 = phone_x1+20, alt_y, phone_x2-20, alt_y+115
    draw_rounded_rect(draw, (ax1, ay1, ax2, ay2), radius=18, fill=(240, 253, 244, 255), outline=(187, 247, 208, 255), width=2)
    draw.text((ax1+18, ay1+14), "🚆 PROACTIVE MULTI-MODAL ALTERNATIVE (Saves ~35 mins)", fill=(22, 101, 52, 255), font=get_font(13, bold=True))
    draw.text((ax1+18, ay1+36), "Switch to Konkan Railway DEMU Train at Gokarna Road Station.", fill=(21, 128, 61, 255), font=f_small)
    draw.text((ax1+18, ay1+56), "Direct rail bypass to Kumta Campus Gate (departs in 12 mins).", fill=(71, 85, 105, 255), font=f_small)

    # Action pill button inside card
    draw_rounded_rect(draw, (ax1+18, ay1+78, ax1+220, ay1+104), radius=8, fill=(22, 163, 74, 255))
    draw.text((ax1+30, ay1+82), "View Railway Timetable ➔", fill=(255, 255, 255, 255), font=get_font(12, bold=True))

    # Bottom App Navigation Bar
    nav_y1, nav_y2 = phone_y2-65, phone_y2
    draw_rounded_rect(draw, (phone_x1, nav_y1, phone_x2, nav_y2), radius=28, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=1)
    nav_items = ["🏠 Home", "🗺️ Bus Radar", "⏱️ Schedule", "🚨 SOS Pass", "👤 Profile"]
    for i, itm in enumerate(nav_items):
        col = (37, 99, 235, 255) if i == 1 else (100, 116, 139, 255)
        draw.text((phone_x1+30 + i*118, nav_y1+20), itm, fill=col, font=get_font(13, bold=(i==1)))

    img.save(output_path, "PNG")
    print(f"Student UI/UX Mockup saved: {output_path}")

# ==============================================================================
# MOCKUP 2: TEACHER DESKTOP SAFETY COMMAND CENTER
# ==============================================================================
def create_teacher_mockup(output_path):
    w, h = 1600, 950
    img = Image.new("RGBA", (w, h), (15, 23, 42, 255)) # Sleek dark-mode enterprise theme
    draw = ImageDraw.Draw(img)

    f_brand = get_font(24, bold=True)
    f_title = get_font(19, bold=True)
    f_sub = get_font(14, bold=False)
    f_body = get_font(14, bold=False)
    f_btn = get_font(14, bold=True)
    f_small = get_font(12, bold=False)
    f_kpi = get_font(32, bold=True)

    # Top Navigation Header
    draw_rounded_rect(draw, (20, 20, w-20, 85), radius=14, fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=1)
    draw.text((45, 36), "🏫 Campus Transit — Faculty & Transport Safety Radar", fill=(255, 255, 255, 255), font=f_brand)
    draw.text((45, 62), "Uttara Kannada NH-66 Corridor • Real-Time GTFS Telemetry & Attendance Exemption System", fill=(148, 163, 184, 255), font=f_small)

    # Faculty Profile Pill on top right
    draw_rounded_rect(draw, (w-380, 32, w-40, 75), radius=10, fill=(15, 23, 42, 255), outline=(51, 65, 85, 255), width=1)
    draw.text((w-365, 42), "👨‍🏫 Prof. K. R. Nayak (Chief Transport Officer)", fill=(241, 245, 249, 255), font=get_font(13, bold=True))
    draw.text((w-365, 58), "Dept of Student Welfare • Live Session Active", fill=(16, 185, 129, 255), font=get_font(11, bold=False))

    # KPI Row (5 Metrics Tiles)
    kpi_y = 100
    kpi_w = 300
    kpis = [
        ("TRACKED STUDENTS", "42", "#F8FAFC", (51, 65, 85)),
        ("REACHED COLLEGE ✓", "28", "#10B981", (6, 95, 70)),
        ("ONBOARD BUSES 🚌", "11", "#3B82F6", (30, 64, 175)),
        ("WAITING AT STOP ⏳", "2", "#F59E0B", (146, 64, 14)),
        ("BUS INCIDENT 🚨", "1", "#EF4444", (153, 27, 27))
    ]
    for i, (label, val, col_hex, bg_tuple) in enumerate(kpis):
        kx1 = 20 + i*(kpi_w+15)
        kx2 = kx1 + kpi_w
        draw_rounded_rect(draw, (kx1, kpi_y, kx2, kpi_y+85), radius=12, fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=1)
        # Accent top bar
        r = int(col_hex[1:3], 16)
        g = int(col_hex[3:5], 16)
        b = int(col_hex[5:7], 16)
        draw_rounded_rect(draw, (kx1, kpi_y, kx2, kpi_y+6), radius=3, fill=(r, g, b, 255))
        draw.text((kx1+18, kpi_y+16), label, fill=(148, 163, 184, 255), font=get_font(11, bold=True))
        draw.text((kx1+18, kpi_y+36), val, fill=(r, g, b, 255), font=f_kpi)

    # 3-Column Layout: Left Search/Isolation (380px), Center Live Map (820px), Right Telemetry (340px)
    main_y = 200

    # ------------------ LEFT COLUMN: STUDENT ISOLATION CONSOLE ------------------
    lx1, lx2 = 20, 420
    ly1, ly2 = main_y, h-30
    draw_rounded_rect(draw, (lx1, ly1, lx2, ly2), radius=14, fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=1)
    draw.text((lx1+20, ly1+18), "🔍 Student Isolation Console", fill=(255, 255, 255, 255), font=f_title)
    draw.text((lx1+20, ly1+42), "Type USN or Name to isolate single student telemetry:", fill=(148, 163, 184, 255), font=f_small)

    # Search Bar
    draw_rounded_rect(draw, (lx1+20, ly1+68, lx2-20, ly1+114), radius=10, fill=(15, 23, 42, 255), outline=(59, 130, 246, 255), width=2)
    draw.text((lx1+36, ly1+82), "🔎 4VP22CS014 (Aditya Hegde)", fill=(248, 250, 252, 255), font=get_font(14, bold=True))

    # Isolated Student Profile Card
    card_y = ly1 + 130
    draw_rounded_rect(draw, (lx1+20, card_y, lx2-20, card_y+380), radius=14, fill=(15, 23, 42, 255), outline=(37, 99, 235, 255), width=2)

    # Header in card
    draw_rounded_rect(draw, (lx1+20, card_y, lx2-20, card_y+55), radius=12, fill=(37, 99, 235, 255))
    draw.text((lx1+35, card_y+16), "🎓 ISOLATED STUDENT RECORD", fill=(255, 255, 255, 255), font=get_font(14, bold=True))

    draw.text((lx1+35, card_y+75), "Student Name:", fill=(148, 163, 184, 255), font=f_small)
    draw.text((lx1+35, card_y+95), "Aditya Hegde", fill=(255, 255, 255, 255), font=get_font(18, bold=True))

    draw.text((lx1+35, card_y+130), "College USN / ID:", fill=(148, 163, 184, 255), font=f_small)
    draw.text((lx1+35, card_y+150), "4VP22CS014  •  CSE (6th Sem)", fill=(56, 189, 248, 255), font=get_font(15, bold=True))

    draw.text((lx1+35, card_y+185), "Live Commute Status:", fill=(148, 163, 184, 255), font=f_small)
    draw.text((lx1+35, card_y+205), "🚌 ONBOARD (KA-47-F-1204)", fill=(96, 165, 250, 255), font=get_font(15, bold=True))

    draw.text((lx1+35, card_y+240), "Current Location & Timestamp:", fill=(148, 163, 184, 255), font=f_small)
    draw.text((lx1+35, card_y+260), "Near Aghanashini Cross • ⏱️ 08:35 AM", fill=(226, 232, 240, 255), font=get_font(14, bold=False))

    # Delay metric box inside card
    draw_rounded_rect(draw, (lx1+35, card_y+295, lx2-35, card_y+345), radius=10, fill=(69, 26, 3, 255), outline=(245, 158, 11, 255), width=1)
    draw.text((lx1+48, card_y+305), "⏱️ Bus Delay: +25 mins", fill=(251, 191, 36, 255), font=get_font(13, bold=True))
    draw.text((lx1+48, card_y+324), "⚠️ Status: LATE FOR 1ST PERIOD LECTURE", fill=(252, 211, 77, 255), font=get_font(11, bold=True))

    # Action Button: Grant Exemption
    btn_ex_y = card_y + 400
    draw_rounded_rect(draw, (lx1+20, btn_ex_y, lx2-20, btn_ex_y+50), radius=12, fill=(16, 185, 129, 255))
    draw.text((lx1+38, btn_ex_y+15), "📢 Grant Bus Delay Attendance Exemption", fill=(255, 255, 255, 255), font=f_btn)

    # ------------------ CENTER COLUMN: UNIFIED LIVE RADAR MAP ------------------
    cx1, cx2 = 440, 1220
    cy1, cy2 = main_y, h-30
    draw_rounded_rect(draw, (cx1, cy1, cx2, cy2), radius=14, fill=(15, 23, 42, 255), outline=(51, 65, 85, 255), width=1)

    # Map Header Bar
    draw_rounded_rect(draw, (cx1, cy1, cx2, cy1+50), radius=12, fill=(30, 41, 59, 255))
    draw.text((cx1+20, cy1+16), "🗺️ Live Google Maps Unified Transit Radar (NH-66 Coastal Corridor)", fill=(255, 255, 255, 255), font=get_font(15, bold=True))
    draw.text((cx2-230, cy1+16), "🟢 Auto-Refreshing (5s)", fill=(16, 185, 129, 255), font=get_font(13, bold=True))

    # Render vector road representation
    # Background terrain
    draw_rounded_rect(draw, (cx1+15, cy1+60, cx2-15, cy2-60), radius=10, fill=(24, 33, 47, 255))

    # Coastline & Water
    draw.polygon([(cx1+15, cy1+60), (cx1+180, cy1+60), (cx1+240, cy1+280), (cx1+190, cy1+480), (cx1+220, cy2-60), (cx1+15, cy2-60)], fill=(12, 74, 110, 255))
    draw.text((cx1+45, cy1+180), "ARABIAN SEA", fill=(56, 189, 248, 140), font=get_font(16, bold=True))

    # NH-66 Highway Route
    road_pts = [(cx1+280, cy1+80), (cx1+360, cy1+180), (cx1+460, cy1+320), (cx1+520, cy1+440), (cx1+590, cy2-80)]
    draw.line(road_pts, fill=(59, 130, 246, 255), width=8)

    # Alternate Coastal Bypass (Green dashed)
    draw.line([(cx1+280, cy1+80), (cx1+220, cy1+240), (cx1+330, cy1+380), (cx1+460, cy1+320)], fill=(16, 185, 129, 255), width=4)

    # Isolated Student Focus Ring on Map
    target_bus_x, target_bus_y = cx1+460, cy1+320
    draw.ellipse((target_bus_x-35, target_bus_y-35, target_bus_x+35, target_bus_y+35), outline=(56, 189, 248, 255), width=2)
    draw.ellipse((target_bus_x-18, target_bus_y-18, target_bus_x+18, target_bus_y+18), fill=(37, 99, 235, 255), outline=(255, 255, 255, 255), width=3)
    draw_rounded_rect(draw, (target_bus_x-140, target_bus_y-75, target_bus_x+140, target_bus_y-25), radius=8, fill=(15, 23, 42, 240), outline=(56, 189, 248, 255), width=1)
    draw.text((target_bus_x-128, target_bus_y-68), "🎯 Aditya Hegde (KA-47-F-1204)", fill=(255, 255, 255, 255), font=get_font(12, bold=True))
    draw.text((target_bus_x-128, target_bus_y-48), "Speed: 42 km/h • Delay: +25 mins", fill=(251, 191, 36, 255), font=get_font(11, bold=True))

    # Campus Destination Pin
    campus_x, campus_y = cx1+590, cy2-80
    draw.ellipse((campus_x-14, campus_y-14, campus_x+14, campus_y+14), fill=(16, 185, 129, 255), outline=(255, 255, 255, 255), width=3)
    draw.text((campus_x-120, campus_y-30), "🏫 College Campus (Kumta)", fill=(52, 211, 153, 255), font=get_font(13, bold=True))

    # Map Legend Bar at bottom
    draw.text((cx1+25, cy2-40), "━ NH-66 Highway Route (Blue)   ┅ Coastal Bypass (Green)   ⬤ Student GPS Focus   🚨 Incident Marker", fill=(148, 163, 184, 255), font=get_font(12, bold=False))

    # ------------------ RIGHT COLUMN: INCIDENTS & FLEET ------------------
    rx1, rx2 = 1240, w-20
    ry1, ry2 = main_y, h-30
    draw_rounded_rect(draw, (rx1, ry1, rx2, ry2), radius=14, fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=1)
    draw.text((rx1+18, ry1+18), "🚨 Active Incident Alert", fill=(248, 113, 113, 255), font=f_title)

    # Incident Box with Geotagged Photo Simulation
    inc_y = ry1 + 55
    draw_rounded_rect(draw, (rx1+16, inc_y, rx2-16, inc_y+260), radius=12, fill=(69, 10, 10, 255), outline=(239, 68, 68, 255), width=2)
    draw.text((rx1+28, inc_y+14), "🛞 Tyre Puncture Breakdown", fill=(254, 202, 202, 255), font=get_font(15, bold=True))
    draw.text((rx1+28, inc_y+36), "Reported by: Aditya Hegde (08:20 AM)", fill=(248, 113, 113, 255), font=f_small)

    # Photo Box
    draw_rounded_rect(draw, (rx1+28, inc_y+60, rx2-28, inc_y+160), radius=8, fill=(30, 41, 59, 255))
    draw.text((rx1+80, inc_y+100), "📸 [Verified Geotagged Photo]", fill=(203, 213, 225, 255), font=get_font(13, bold=True))

    draw.text((rx1+28, inc_y+175), "📍 Location: Near Aghanashini Bridge", fill=(254, 226, 226, 255), font=f_small)
    draw.text((rx1+28, inc_y+195), "⏱️ Delay Added: +25 mins", fill=(252, 165, 165, 255), font=get_font(13, bold=True))

    draw_rounded_rect(draw, (rx1+28, inc_y+220, rx2-28, inc_y+250), radius=6, fill=(220, 38, 38, 255))
    draw.text((rx1+70, inc_y+227), "📞 Dispatch Kumta Depot", fill=(255, 255, 255, 255), font=get_font(12, bold=True))

    # Active Fleet Table Summary
    fleet_y = inc_y + 280
    draw.text((rx1+18, fleet_y), "🚌 Active Fleet Telemetry", fill=(255, 255, 255, 255), font=f_title)
    fleet_buses = [
        ("KA-47-F-1204", "Kumta-Gokarna", "+25m Delay"),
        ("KA-47-F-0982", "Kumta-Honnavar", "+6m Delay"),
        ("KA-47-F-1550", "Karwar Express", "On-Time"),
        ("KA-47-F-0811", "Siddapura Ghat", "+8m Delay")
    ]
    for idx, (b_id, r_name, d_status) in enumerate(fleet_buses):
        by = fleet_y + 35 + idx*48
        draw_rounded_rect(draw, (rx1+16, by, rx2-16, by+40), radius=8, fill=(15, 23, 42, 255), outline=(51, 65, 85, 255), width=1)
        draw.text((rx1+24, by+12), b_id, fill=(241, 245, 249, 255), font=get_font(12, bold=True))
        col_d = (248, 113, 113, 255) if "+25" in d_status else ((251, 191, 36, 255) if "+8" in d_status or "+6" in d_status else (52, 211, 153, 255))
        draw.text((rx2-120, by+12), d_status, fill=col_d, font=get_font(12, bold=True))

    img.save(output_path, "PNG")
    print(f"Teacher UI/UX Mockup saved: {output_path}")

if __name__ == "__main__":
    out_dir = r"D:\gtfs_transit_system"
    create_student_mockup(os.path.join(out_dir, "ui_mockup_student_mobile.png"))
    create_teacher_mockup(os.path.join(out_dir, "ui_mockup_teacher_dashboard.png"))
