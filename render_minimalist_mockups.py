import sys
sys.path.insert(0, r"D:\site_packages")

import os
from PIL import Image, ImageDraw, ImageFont

def get_font(size, bold=False):
    font_paths = [
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf"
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
# MINIMALIST DESIGN 1: STUDENT MOBILE (Apple / Uber Transit Aesthetic)
# ==============================================================================
def create_minimalist_student_mockup(output_path):
    w, h = 820, 1360
    # Clean neutral background
    img = Image.new("RGBA", (w, h), (249, 250, 251, 255))
    draw = ImageDraw.Draw(img)

    f_greeting = get_font(24, bold=True)
    f_sub = get_font(14, bold=False)
    f_h2 = get_font(16, bold=True)
    f_body = get_font(14, bold=False)
    f_body_bold = get_font(14, bold=True)
    f_small = get_font(12, bold=False)
    f_big_time = get_font(52, bold=True)
    f_tab = get_font(12, bold=False)

    # Smartphone Outer Frame (Minimalist White/Silver border)
    px1, py1, px2, py2 = 130, 40, 690, 1300
    # Soft drop shadow
    draw_rounded_rect(draw, (px1-2, py1-2, px2+2, py2+2), radius=48, fill=(229, 231, 235, 255))
    # Phone body
    draw_rounded_rect(draw, (px1, py1, px2, py2), radius=46, fill=(255, 255, 255, 255))

    # Dynamic Island (Minimal black pill)
    draw_rounded_rect(draw, (360, py1+14, 460, py1+40), radius=13, fill=(17, 24, 39, 255))

    # Status Bar
    draw.text((px1+36, py1+18), "9:41", fill=(17, 24, 39, 255), font=get_font(13, bold=True))
    draw.text((px2-75, py1+18), "100%", fill=(107, 114, 128, 255), font=get_font(12, bold=False))

    # Top App Bar / Greeting
    top_y = py1 + 65
    draw.text((px1+32, top_y), "Good morning, Aditya", fill=(17, 24, 39, 255), font=f_greeting)
    draw.text((px1+32, top_y+32), "4VP22CS014  •  CSE 6th Sem", fill=(107, 114, 128, 255), font=f_sub)

    # Profile Avatar Circle (Minimal initials)
    draw.ellipse((px2-72, top_y+4, px2-32, top_y+44), fill=(243, 244, 246, 255), outline=(229, 231, 235, 255), width=1)
    draw.text((px2-59, top_y+16), "AH", fill=(55, 65, 81, 255), font=get_font(13, bold=True))

    # Divider line
    draw.line([(px1+32, top_y+68), (px2-32, top_y+68)], fill=(243, 244, 246, 255), width=1)

    # Status Selector Title
    s_y = top_y + 85
    draw.text((px1+32, s_y), "Commute status", fill=(17, 24, 39, 255), font=f_h2)

    # Minimal Segmented Control (Pill Style)
    seg_y = s_y + 30
    seg_h = 44
    draw_rounded_rect(draw, (px1+32, seg_y, px2-32, seg_y+seg_h), radius=10, fill=(243, 244, 246, 255))

    # 3 Flat Segments: Waiting, Onboard (Selected), Reached
    seg_w = (px2 - px1 - 64) // 3
    # Selected Pill (Onboard) - Solid charcoal/black
    draw_rounded_rect(draw, (px1+32+seg_w+2, seg_y+3, px1+32+2*seg_w-2, seg_y+seg_h-3), radius=8, fill=(17, 24, 39, 255))

    # Segment labels
    draw.text((px1+32+28, seg_y+13), "Waiting", fill=(107, 114, 128, 255), font=f_body)
    draw.text((px1+32+seg_w+26, seg_y+13), "Onboard", fill=(255, 255, 255, 255), font=f_body_bold)
    draw.text((px1+32+2*seg_w+26, seg_y+13), "Reached", fill=(107, 114, 128, 255), font=f_body)

    # Main Hero Card: Live Bus Arrival
    hero_y = seg_y + seg_h + 24
    hx1, hy1, hx2, hy2 = px1+32, hero_y, px2-32, hero_y+260
    draw_rounded_rect(draw, (hx1, hy1, hx2, hy2), radius=16, fill=(255, 255, 255, 255), outline=(229, 231, 235, 255), width=1)

    # Route Subtitle
    draw.text((hx1+24, hy1+22), "GOKARNA CROSS  ➔  CAMPUS", fill=(107, 114, 128, 255), font=get_font(11, bold=True))
    draw.text((hx1+24, hy1+40), "KA-47-F-1204", fill=(17, 24, 39, 255), font=get_font(18, bold=True))

    # Big Clean Arrival Time
    draw.text((hx1+24, hy1+72), "8 min", fill=(17, 24, 39, 255), font=f_big_time)
    draw.text((hx1+24, hy1+142), "Arriving at 08:48 AM • 3.8 km away", fill=(107, 114, 128, 255), font=f_sub)

    # Thin Divider
    draw.line([(hx1+24, hy1+180), (hx2-24, hy1+180)], fill=(243, 244, 246, 255), width=1)

    # Delay / Status Pill (Subtle amber badge, no neon glow)
    draw_rounded_rect(draw, (hx1+24, hy1+200, hx1+135, hy1+232), radius=6, fill=(254, 243, 199, 255))
    draw.text((hx1+36, hy1+208), "+12m delay", fill=(146, 64, 14, 255), font=get_font(12, bold=True))
    draw.text((hx1+148, hy1+208), "Running late for 1st period", fill=(107, 114, 128, 255), font=f_small)

    # Minimalist Map Card
    map_y = hy2 + 20
    mx1, my1, mx2, my2 = px1+32, map_y, px2-32, map_y+240
    draw_rounded_rect(draw, (mx1, my1, mx2, my2), radius=16, fill=(249, 250, 251, 255), outline=(229, 231, 235, 255), width=1)

    # Road line (clean minimalist gray/blue line)
    draw.line([(mx1+40, my1+190), (mx1+140, my1+140), (mx1+240, my1+110), (mx1+360, my1+70), (mx1+460, my1+45)], fill=(209, 213, 219, 255), width=6)
    draw.line([(mx1+40, my1+190), (mx1+240, my1+110)], fill=(37, 99, 235, 255), width=4) # Traveled segment

    # Bus Marker (Minimal dot with label)
    bx, by = mx1+240, my1+110
    draw.ellipse((bx-8, by-8, bx+8, by+8), fill=(37, 99, 235, 255), outline=(255, 255, 255, 255), width=2)
    draw.text((bx+14, by-10), "Bus 1204", fill=(17, 24, 39, 255), font=get_font(12, bold=True))

    # Stop Marker
    sx, sy = mx1+460, my1+45
    draw.ellipse((sx-6, sy-6, sx+6, sy+6), fill=(17, 24, 39, 255))
    draw.text((sx-80, sy-22), "Campus Gate", fill=(107, 114, 128, 255), font=get_font(11, bold=True))

    # Minimal Notice at bottom of map
    draw.text((mx1+20, my2-32), "Live GPS updated 4s ago", fill=(156, 163, 175, 255), font=get_font(11, bold=False))

    # Proactive Alternative Card (Simple, subtle text row)
    alt_y = my2 + 18
    ax1, ay1, ax2, ay2 = px1+32, alt_y, px2-32, alt_y+75
    draw_rounded_rect(draw, (ax1, ay1, ax2, ay2), radius=12, fill=(255, 255, 255, 255), outline=(229, 231, 235, 255), width=1)
    draw.text((ax1+20, ay1+18), "Faster alternative available", fill=(17, 24, 39, 255), font=f_body_bold)
    draw.text((ax1+20, ay1+40), "DEMU 10102 departs in 14m • Saves 35 mins ➔", fill=(37, 99, 235, 255), font=f_small)

    # Minimal Bottom Nav Bar (No heavy icons, simple typography)
    ny1, ny2 = py2-55, py2
    draw.line([(px1, ny1), (px2, ny1)], fill=(243, 244, 246, 255), width=1)
    tabs = ["Home", "Route", "Schedule", "Profile"]
    for i, t in enumerate(tabs):
        tx = px1 + 45 + i*135
        col = (17, 24, 39, 255) if i == 0 else (156, 163, 175, 255)
        draw.text((tx, ny1+18), t, fill=col, font=get_font(13, bold=(i==0)))

    img.save(output_path, "PNG")
    print(f"Minimalist Student Mockup saved: {output_path}")

# ==============================================================================
# MINIMALIST DESIGN 2: TEACHER DASHBOARD (Linear / Stripe Style Aesthetic)
# ==============================================================================
def create_minimalist_teacher_mockup(output_path):
    w, h = 1500, 900
    # Clean white background
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    f_logo = get_font(17, bold=True)
    f_h1 = get_font(20, bold=True)
    f_h2 = get_font(15, bold=True)
    f_body = get_font(13, bold=False)
    f_body_bold = get_font(13, bold=True)
    f_small = get_font(11, bold=False)
    f_stat_val = get_font(24, bold=True)

    # Top Navbar (Clean 1px border)
    nav_h = 60
    draw.line([(0, nav_h), (w, nav_h)], fill=(229, 231, 235, 255), width=1)

    # Logo / Breadcrumb
    draw.text((36, 18), "Transit", fill=(17, 24, 39, 255), font=f_logo)
    draw.text((95, 18), "/  Campus Radar", fill=(107, 114, 128, 255), font=get_font(15, bold=False))

    # Center Search Bar (Minimalist Linear style)
    sx1, sy1, sx2, sy2 = 450, 12, 850, 48
    draw_rounded_rect(draw, (sx1, sy1, sx2, sy2), radius=8, fill=(249, 250, 251, 255), outline=(229, 231, 235, 255), width=1)
    draw.text((sx1+14, sy1+10), "Search USN or student name... (Press /)", fill=(156, 163, 175, 255), font=f_body)

    # Right Profile
    draw.text((w-240, 20), "Prof. K. R. Nayak", fill=(17, 24, 39, 255), font=f_body_bold)
    draw.text((w-85, 20), "Transport", fill=(107, 114, 128, 255), font=f_small)

    # Metrics Summary Row (Flat, clean numbers with dividers)
    stat_y = nav_h + 20
    draw_rounded_rect(draw, (36, stat_y, w-36, stat_y+75), radius=10, fill=(249, 250, 251, 255), outline=(229, 231, 235, 255), width=1)

    metrics = [
        ("TOTAL TRACKED", "42"),
        ("ARRIVED ON CAMPUS", "28"),
        ("EN ROUTE BUSES", "11"),
        ("WAITING AT STOPS", "2"),
        ("REPORTED DELAY (>15M)", "3")
    ]
    col_w = (w - 72) // len(metrics)
    for i, (lbl, val) in enumerate(metrics):
        mx = 36 + i*col_w
        draw.text((mx+24, stat_y+16), lbl, fill=(107, 114, 128, 255), font=get_font(10, bold=True))
        # Value
        v_col = (17, 24, 39, 255) if i != 4 else (180, 83, 9, 255)
        draw.text((mx+24, stat_y+34), val, fill=v_col, font=f_stat_val)
        if i < len(metrics) - 1:
            draw.line([(mx+col_w, stat_y+16), (mx+col_w, stat_y+58)], fill=(229, 231, 235, 255), width=1)

    # Two-Column Workspace (Left 420px, Right Rest)
    main_y = stat_y + 95

    # ------------------ LEFT COLUMN: STUDENT ISOLATION FOCUS ------------------
    lx1, ly1, lx2, ly2 = 36, main_y, 480, h-36
    draw_rounded_rect(draw, (lx1, ly1, lx2, ly2), radius=12, fill=(255, 255, 255, 255), outline=(229, 231, 235, 255), width=1)

    # Card Title
    draw.text((lx1+24, ly1+20), "Student isolation", fill=(17, 24, 39, 255), font=f_h1)
    draw.text((lx1+24, ly1+48), "Active search query: 4VP22CS014", fill=(107, 114, 128, 255), font=f_small)

    # Focused Student Details Box
    bx1, by1, bx2, by2 = lx1+20, ly1+75, lx2-20, ly1+310
    draw_rounded_rect(draw, (bx1, by1, bx2, by2), radius=10, fill=(249, 250, 251, 255), outline=(229, 231, 235, 255), width=1)

    draw.text((bx1+18, by1+18), "Aditya Hegde", fill=(17, 24, 39, 255), font=get_font(17, bold=True))
    draw.text((bx1+18, by1+42), "4VP22CS014  •  CSE 6th Sem", fill=(107, 114, 128, 255), font=f_body)

    draw.line([(bx1+18, by1+72), (bx2-18, by1+72)], fill=(229, 231, 235, 255), width=1)

    # Attributes
    attrs = [
        ("Status", "Onboard Bus KA-47-F-1204"),
        ("Location", "Near Aghanashini Cross (08:35 AM)"),
        ("Delay duration", "+15 mins (Moderate)"),
        ("Class impact", "Late for 1st period lecture")
    ]
    for idx, (k, v) in enumerate(attrs):
        ay = by1 + 86 + idx*32
        draw.text((bx1+18, ay), k, fill=(107, 114, 128, 255), font=f_body)
        draw.text((bx1+140, ay), v, fill=(17, 24, 39, 255), font=f_body_bold if "15" in v else f_body)

    # Minimalist Action Button: Issue Exemption
    btn_y = by2 + 16
    draw_rounded_rect(draw, (bx1, btn_y, bx2, btn_y+42), radius=8, fill=(17, 24, 39, 255))
    draw.text((bx1+70, btn_y+12), "Issue late attendance pass", fill=(255, 255, 255, 255), font=f_body_bold)

    # Recent Check-in List (Clean plain rows)
    draw.text((lx1+24, btn_y+65), "Other en route students", fill=(17, 24, 39, 255), font=f_h2)
    students = [
        ("Sneha Naik", "4VP22EC032", "On-time", "+3m"),
        ("Rahul Bhat", "4VP23ME005", "Waiting", "+0m"),
        ("Pooja Gaonkar", "4VP22IS028", "Onboard", "+5m")
    ]
    for i, (name, usn, st_tag, d_val) in enumerate(students):
        ry = btn_y + 95 + i*44
        draw.line([(lx1+20, ry), (lx2-20, ry)], fill=(243, 244, 246, 255), width=1)
        draw.text((lx1+24, ry+12), name, fill=(17, 24, 39, 255), font=f_body)
        draw.text((lx1+160, ry+12), usn, fill=(156, 163, 175, 255), font=f_small)
        draw.text((lx2-65, ry+12), d_val, fill=(107, 114, 128, 255), font=f_small)

    # ------------------ RIGHT COLUMN: MINIMALIST MAP RADAR ------------------
    rx1, ry1, rx2, ry2 = 504, main_y, w-36, h-36
    draw_rounded_rect(draw, (rx1, ry1, rx2, ry2), radius=12, fill=(249, 250, 251, 255), outline=(229, 231, 235, 255), width=1)

    # Map Toolbar
    draw.text((rx1+24, ry1+20), "Corridor radar  •  NH-66 Gokarna to Kumta", fill=(17, 24, 39, 255), font=f_h2)
    draw.text((rx2-160, ry1+20), "Live GPS  •  5s sync", fill=(16, 185, 129, 255), font=f_small)
    draw.line([(rx1, ry1+52), (rx2, ry1+52)], fill=(229, 231, 235, 255), width=1)

    # Clean map path (Soft gray lines with single blue route)
    # Background road grid
    draw.line([(rx1+50, ry1+120), (rx2-50, ry1+120)], fill=(243, 244, 246, 255), width=1)
    draw.line([(rx1+50, ry1+300), (rx2-50, ry1+300)], fill=(243, 244, 246, 255), width=1)

    # Main Highway curve (Soft slate blue, no glowing artifacts)
    draw.line([(rx1+100, ry1+420), (rx1+280, ry1+320), (rx1+480, ry1+240), (rx1+680, ry1+160), (rx1+820, ry1+120)], fill=(209, 213, 219, 255), width=5)
    # Active bus section
    draw.line([(rx1+100, ry1+420), (rx1+480, ry1+240)], fill=(37, 99, 235, 255), width=5)

    # Bus marker (Clean pill with name)
    bx, by = rx1+480, ry1+240
    draw.ellipse((bx-8, by-8, bx+8, by+8), fill=(37, 99, 235, 255), outline=(255, 255, 255, 255), width=2)

    # Callout card on map for isolated student
    draw_rounded_rect(draw, (bx-10, by-72, bx+210, by-20), radius=8, fill=(255, 255, 255, 255), outline=(209, 213, 219, 255), width=1)
    draw.text((bx+6, by-64), "Aditya Hegde (KA-47-F-1204)", fill=(17, 24, 39, 255), font=get_font(12, bold=True))
    draw.text((bx+6, by-44), "Speed 42 km/h  •  Delay +15m", fill=(107, 114, 128, 255), font=get_font(11, bold=False))

    # Destination Pin (College)
    dx, dy = rx1+820, ry1+120
    draw.ellipse((dx-7, dy-7, dx+7, dy+7), fill=(17, 24, 39, 255))
    draw.text((dx-40, dy+14), "College Campus", fill=(17, 24, 39, 255), font=get_font(12, bold=True))

    # Minimal Legend at bottom
    draw.text((rx1+24, ry2-32), "━ Active Route    ┄ Alternate Road    ⬤ Vehicle Location", fill=(156, 163, 175, 255), font=f_small)

    img.save(output_path, "PNG")
    print(f"Minimalist Teacher Mockup saved: {output_path}")

if __name__ == "__main__":
    out_dir = r"D:\gtfs_transit_system"
    create_minimalist_student_mockup(os.path.join(out_dir, "ui_mockup_student_minimalist.png"))
    create_minimalist_teacher_mockup(os.path.join(out_dir, "ui_mockup_teacher_minimalist.png"))
