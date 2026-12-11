# Copyright 2026 obgwew
# Source art for the desktop test-ad images (flet_admob.desktop_test).
import os
from PIL import Image, ImageDraw, ImageFont

# رسمة صغيرة (أقل من 144x144) بدون تنعيم، مثل برنامج الرسام في ويندوز 7
W = H = 128
img = Image.new("RGB", (W, H), (235, 215, 170))  # الجدار
d = ImageDraw.Draw(img)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (70, 120, 230)
DBLUE = (40, 80, 180)
BROWN = (150, 100, 50)
PINK = (255, 150, 170)

# ---------- غرفة المعيشة ----------
# الأرضية
d.rectangle((0, 90, W, H), fill=(170, 110, 60))
d.line((0, 90, W, 90), fill=BLACK)
for y in (100, 110, 120):
    d.line((0, y, W, y), fill=(140, 90, 45))
# سجادة
d.ellipse((24, 104, 104, 126), fill=(200, 60, 60), outline=BLACK)
d.ellipse((34, 108, 94, 122), outline=(255, 200, 100))
# إطار الجدار السفلي
d.rectangle((0, 84, W, 90), fill=(120, 80, 40), outline=BLACK)

# لافتة النص على الجدار
d.rectangle((24, 4, 104, 22), fill=WHITE, outline=BLACK)
font = ImageFont.load_default()
d.text((30, 8), "ads and test", fill=BLACK, font=font)

# نافذة
d.rectangle((6, 30, 40, 68), fill=(150, 210, 255), outline=BLACK)
d.line((23, 30, 23, 68), fill=BLACK)
d.line((6, 49, 40, 49), fill=BLACK)

# كنبة
d.rectangle((84, 40, 124, 84), fill=(130, 60, 150), outline=BLACK)
d.rectangle((88, 44, 120, 62), fill=(160, 90, 180), outline=BLACK)
d.rectangle((88, 62, 120, 84), fill=(160, 90, 180), outline=BLACK)
d.line((104, 62, 104, 84), fill=BLACK)

# مصباح
d.line((60, 46, 60, 84), fill=BLACK, width=2)
d.polygon([(50, 46), (70, 46), (64, 32), (56, 32)], fill=(255, 230, 120), outline=BLACK)

# جحر الفأر
d.pieslice((0, 70, 14, 92), 180, 360, fill=BLACK)

# ---------- الفأر البني (يهرب لليسار) ----------
d.line((50, 106, 58, 98), fill=BLACK)                                  # الذيل
d.line((58, 98, 62, 102), fill=BLACK)
d.ellipse((30, 98, 52, 112), fill=BROWN, outline=BLACK)               # الجسم
d.ellipse((22, 98, 36, 110), fill=BROWN, outline=BLACK)               # الرأس
d.ellipse((24, 92, 31, 99), fill=PINK, outline=BLACK)                 # أذن
d.ellipse((31, 92, 38, 99), fill=PINK, outline=BLACK)
d.ellipse((26, 101, 31, 106), fill=WHITE, outline=BLACK)              # عين خائفة
d.point((27, 103), fill=BLACK)
d.point((21, 105), fill=BLACK); d.point((20, 105), fill=BLACK)        # الأنف
d.line((34, 112, 30, 118), fill=BLACK)                                # أرجل تركض
d.line((46, 112, 52, 118), fill=BLACK)
d.line((40, 112, 40, 118), fill=BLACK)
d.line((14, 100, 20, 100), fill=BLACK)                                # خطوط السرعة
d.line((12, 106, 18, 106), fill=BLACK)

# ---------- القط الأزرق (يطارده) ----------
d.line((112, 98, 120, 88), fill=DBLUE, width=3)                       # الذيل
d.line((120, 88, 120, 80), fill=DBLUE, width=3)
d.ellipse((84, 92, 114, 114), fill=BLUE, outline=BLACK)               # الجسم
d.ellipse((92, 98, 106, 110), fill=(190, 215, 255))                   # البطن
d.ellipse((68, 82, 92, 102), fill=BLUE, outline=BLACK)                # الرأس
d.polygon([(70, 86), (72, 76), (78, 83)], fill=BLUE, outline=BLACK)   # الآذان
d.polygon([(82, 83), (88, 76), (91, 86)], fill=BLUE, outline=BLACK)
d.ellipse((71, 87, 79, 95), fill=WHITE, outline=BLACK)                # العيون
d.ellipse((81, 87, 89, 95), fill=WHITE, outline=BLACK)
d.point((72, 91), fill=BLACK); d.point((82, 91), fill=BLACK)
d.polygon([(66, 94), (70, 92), (70, 96)], fill=PINK, outline=BLACK)   # الأنف
d.arc((70, 94, 84, 102), 20, 160, fill=BLACK)                         # فم مفتوح
d.line((66, 97, 58, 95), fill=BLACK)                                  # شوارب
d.line((66, 99, 58, 101), fill=BLACK)
d.line((88, 102, 72, 110), fill=BLUE, width=3)                        # ذراع ممدودة
d.line((72, 110, 66, 110), fill=BLACK)
d.line((92, 114, 84, 122), fill=BLACK, width=2)                       # أرجل تركض
d.line((106, 114, 112, 122), fill=BLACK, width=2)
d.line((118, 100, 126, 100), fill=BLACK)                              # خطوط السرعة
d.line((120, 108, 127, 108), fill=BLACK)

# حفظ الصورة في نفس مجلد الملف
folder = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(folder, "cat_and_mouse.png")
img.save(path)
print("Saved:", path)
