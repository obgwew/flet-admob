# Copyright 2026 obgwew
# Source art for the desktop test-ad images (flet_admob.desktop_test).
import os
from PIL import Image, ImageDraw, ImageFont

# رسمة صغيرة (أقل من 144x144) بدون تنعيم، مثل برنامج الرسام في ويندوز 7
W = H = 128
img = Image.new("RGB", (W, H), (120, 190, 255))  # ماء
d = ImageDraw.Draw(img)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BROWN = (140, 90, 40)
YELLOW = (255, 235, 0)
RED = (230, 30, 30)
TEAL = (110, 200, 190)
SAND = (240, 215, 120)

# قاع البحر
d.rectangle((0, 100, W, H), fill=SAND)
for x, y in [(10, 112), (30, 120), (60, 124), (90, 114), (115, 121), (45, 108)]:
    d.point((x, y), fill=(190, 160, 70))
    d.point((x + 1, y), fill=(190, 160, 70))
# عشب بحري
d.line((4, 100, 4, 88), fill=(0, 150, 0))
d.line((8, 100, 10, 90), fill=(0, 150, 0))

# صندوق بني في الخلف
d.rectangle((48, 55, 96, 100), fill=BROWN, outline=BLACK)
d.line((48, 66, 96, 66), fill=BLACK)
d.rectangle((68, 62, 76, 70), fill=(255, 220, 0), outline=BLACK)

# النص
font = ImageFont.load_default()
d.text((20, 3), "it az ads fore", fill=BLACK, font=font)
d.text((14, 15), "freee hampenrger", fill=BLACK, font=font)

# الإسفنج الأصفر (يسار)
d.rectangle((6, 62, 34, 92), fill=YELLOW, outline=BLACK)
d.ellipse((10, 68, 19, 77), fill=WHITE, outline=BLACK)
d.ellipse((21, 68, 30, 77), fill=WHITE, outline=BLACK)
d.point((15, 73), fill=BLACK); d.point((16, 73), fill=BLACK)
d.point((25, 73), fill=BLACK); d.point((26, 73), fill=BLACK)
d.arc((12, 76, 28, 88), 20, 160, fill=BLACK)
d.rectangle((6, 92, 34, 99), fill=BROWN, outline=BLACK)
d.line((14, 99, 14, 108), fill=BLACK)
d.line((26, 99, 26, 108), fill=BLACK)
d.line((6, 78, 0, 86), fill=BLACK)
d.line((34, 78, 40, 70), fill=BLACK)

# الحبار على ساق واحدة (يمين)
d.ellipse((96, 38, 122, 62), fill=TEAL, outline=BLACK)   # الرأس
d.polygon([(109, 50), (103, 58), (111, 58)], fill=(90, 180, 170), outline=BLACK)  # الأنف
d.ellipse((101, 44, 108, 50), fill=WHITE, outline=BLACK)
d.ellipse((111, 44, 118, 50), fill=WHITE, outline=BLACK)
d.point((105, 47), fill=BLACK); d.point((114, 47), fill=BLACK)
d.rectangle((100, 62, 118, 88), fill=(200, 140, 70), outline=BLACK)  # الجسم
d.line((109, 88, 109, 108), fill=BLACK, width=3)          # ساق واحدة
d.line((109, 108, 118, 108), fill=BLACK, width=2)         # القدم
d.line((100, 70, 92, 80), fill=BLACK)                     # الأذرع
d.line((118, 70, 126, 80), fill=BLACK)

# السلطعون (في الأمام)
d.ellipse((50, 102, 80, 120), fill=RED, outline=BLACK)
d.ellipse((38, 96, 50, 106), fill=RED, outline=BLACK)    # كماشة
d.ellipse((80, 96, 92, 106), fill=RED, outline=BLACK)
d.line((50, 106, 44, 104), fill=BLACK)
d.line((80, 106, 86, 104), fill=BLACK)
d.line((58, 102, 58, 97), fill=BLACK)                     # عيون
d.line((72, 102, 72, 97), fill=BLACK)
d.ellipse((56, 94, 60, 98), fill=WHITE, outline=BLACK)
d.ellipse((70, 94, 74, 98), fill=WHITE, outline=BLACK)
for x in (54, 60, 70, 76):                                # أرجل
    d.line((x, 119, x + (-3 if x < 65 else 3), 126), fill=BLACK)
d.arc((58, 106, 72, 116), 20, 160, fill=BLACK)

# حفظ الصورة في نفس مجلد الملف
folder = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(folder, "free_hamburger.png")
img.save(path)
print("Saved:", path)
