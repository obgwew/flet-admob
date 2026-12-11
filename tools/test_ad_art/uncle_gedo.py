# Copyright 2026 obgwew
# Source art for the desktop test-ad images (flet_admob.desktop_test).
import os
from PIL import Image, ImageDraw, ImageFont

# رسمة صغيرة (أقل من 144x144) بدون تنعيم، مثل برنامج الرسام في ويندوز 7
W = H = 128
img = Image.new("RGB", (W, H), (170, 220, 255))  # سماء
d = ImageDraw.Draw(img)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (40, 180, 60)
DGREEN = (20, 120, 40)
ORANGE = (255, 140, 20)
SKIN = (240, 200, 160)
RED = (220, 20, 20)

# أرض
d.rectangle((0, 76, W, H), fill=(150, 200, 100))
d.line((0, 76, W, 76), fill=BLACK)

# ---------- العربية البيضاء (في الخلف) ----------
d.rectangle((2, 22, 96, 66), fill=WHITE, outline=BLACK)               # الصندوق
d.polygon([(96, 34), (116, 34), (126, 50), (126, 66), (96, 66)],
          fill=WHITE, outline=BLACK)                                    # الكابينة
d.polygon([(100, 38), (114, 38), (121, 50), (100, 50)],
          fill=(150, 210, 255), outline=BLACK)                          # الزجاج
for cx in (22, 108):                                                    # العجلات
    d.ellipse((cx - 8, 60, cx + 8, 76), fill=BLACK)
    d.ellipse((cx - 3, 65, cx + 3, 71), fill=(180, 180, 180))

# متفجرات (TNT) فوق العربية
for x in (12, 32, 52):
    d.rectangle((x, 10, x + 14, 22), fill=RED, outline=BLACK)
    d.line((x + 7, 10, x + 10, 4), fill=BLACK)                          # الفتيل
    d.point((x + 10, 3), fill=(255, 200, 0))
    d.point((x + 11, 2), fill=(255, 120, 0))

# النص على العربية
font = ImageFont.load_default()
d.text((8, 28), "ads for froe", fill=BLACK, font=font)
d.text((8, 42), "servises hippy", fill=BLACK, font=font)

# ---------- الرجل العجوز "العم جدو" ----------
d.rectangle((6, 98, 26, 116), fill=(60, 90, 200), outline=BLACK)        # الجسم
d.ellipse((7, 80, 25, 98), fill=SKIN, outline=BLACK)                    # الرأس
d.ellipse((3, 84, 10, 94), fill=(230, 230, 230), outline=BLACK)         # شعر جانبي
d.ellipse((22, 84, 29, 94), fill=(230, 230, 230), outline=BLACK)
d.arc((8, 78, 24, 90), 180, 360, fill=(230, 230, 230), width=2)         # شعر علوي
d.point((12, 87), fill=BLACK); d.point((20, 87), fill=BLACK)            # عيون
d.polygon([(10, 91), (22, 91), (16, 98)], fill=WHITE, outline=BLACK)    # لحية بيضاء
d.line((9, 118, 9, 126), fill=BLACK); d.line((23, 118, 23, 126), fill=BLACK)
d.line((26, 102, 31, 112), fill=BLACK)                                  # عصا
d.line((31, 112, 31, 126), fill=(140, 90, 40), width=2)

# ---------- البيتزا بنظارة ----------
d.ellipse((34, 92, 58, 116), fill=(250, 200, 80), outline=BLACK)
d.ellipse((36, 94, 56, 114), outline=(210, 140, 40))
for x, y in [(40, 106), (50, 108), (46, 96), (52, 100)]:                # ببروني
    d.ellipse((x, y, x + 4, y + 4), fill=RED)
d.ellipse((37, 98, 45, 106), fill=WHITE, outline=BLACK)                 # نظارة
d.ellipse((47, 98, 55, 106), fill=WHITE, outline=BLACK)
d.line((45, 102, 47, 102), fill=BLACK)
d.point((41, 102), fill=BLACK); d.point((51, 102), fill=BLACK)
d.arc((41, 104, 51, 112), 20, 160, fill=BLACK)                          # ابتسامة
d.line((40, 116, 40, 125), fill=BLACK); d.line((52, 116, 52, 125), fill=BLACK)

# ---------- الديناصور الأخضر ----------
d.polygon([(62, 112), (62, 104), (70, 108)], fill=GREEN, outline=BLACK)  # الذيل
d.ellipse((66, 98, 90, 120), fill=GREEN, outline=BLACK)                  # الجسم
for x in (70, 76, 82):                                                   # أشواك
    d.polygon([(x, 99), (x + 3, 92), (x + 6, 99)], fill=DGREEN, outline=BLACK)
d.ellipse((80, 86, 96, 100), fill=GREEN, outline=BLACK)                  # الرأس
d.ellipse((86, 89, 91, 94), fill=WHITE, outline=BLACK)
d.point((89, 92), fill=BLACK)
d.arc((86, 94, 95, 100), 20, 160, fill=BLACK)
d.line((72, 120, 72, 126), fill=BLACK); d.line((84, 120, 84, 126), fill=BLACK)

# ---------- النمر ----------
d.ellipse((98, 98, 124, 118), fill=ORANGE, outline=BLACK)                # الجسم
for x in (104, 110, 116):                                                # خطوط
    d.line((x, 99, x, 107), fill=BLACK, width=2)
d.ellipse((104, 82, 124, 100), fill=ORANGE, outline=BLACK)               # الرأس
d.polygon([(104, 86), (106, 78), (110, 84)], fill=ORANGE, outline=BLACK) # الآذان
d.polygon([(118, 84), (122, 78), (124, 86)], fill=ORANGE, outline=BLACK)
d.point((109, 90), fill=BLACK); d.point((119, 90), fill=BLACK)
d.polygon([(112, 93), (116, 93), (114, 96)], fill=(255, 150, 150), outline=BLACK)
d.line((108, 94, 100, 93), fill=BLACK); d.line((120, 94, 127, 93), fill=BLACK)  # شوارب
d.line((102, 118, 102, 126), fill=BLACK); d.line((120, 118, 120, 126), fill=BLACK)

# حفظ الصورة في نفس مجلد الملف
folder = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(folder, "uncle_gedo.png")
img.save(path)
print("Saved:", path)
