import os
from PIL import Image, ImageDraw, ImageFont

def apply_template(input_img_path, output_img_path, target_w, target_h, language, year, genres, status_text, title=None):
    img = Image.open(input_img_path).convert("RGBA")
    
    # 1. Resize/crop to target dimensions
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h
    
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))
        
    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # 2. Gradient vignette at bottom for badges/text contrast
    vignette = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(vignette)
    
    v_height = int(target_h * 0.40)
    v_start_y = target_h - v_height
    for y in range(v_height):
        alpha = int(220 * (y / v_height) ** 1.3)
        v_draw.line([(0, v_start_y + y), (target_w, v_start_y + y)], fill=(10, 12, 16, alpha))
        
    img = Image.alpha_composite(img, vignette)
    draw = ImageDraw.Draw(img)
    
    # 3. Fonts
    font_badge = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 26 if target_w == 1000 else 28)
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 64 if target_w == 1000 else 70)
    font_footer = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 24 if target_w == 1000 else 26)
    
    # 4. Bottom footer bar
    footer_h = 56 if target_w == 1000 else 62
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text((target_w // 2, target_h - footer_h // 2), "OTT Tracker • otttracker.in", fill=(240, 245, 255), font=font_footer, anchor="mm")
    
    # 5. Badges
    badge1_text = f"[ {language} • {year} • {genres} ]"
    badge2_text = f"[ {status_text} ]"
    
    # Measure badge 1
    b1_bbox = font_badge.getbbox(badge1_text)
    b1_w = b1_bbox[2] - b1_bbox[0] + 32
    b1_h = b1_bbox[3] - b1_bbox[1] + 18
    
    # Measure badge 2
    b2_bbox = font_badge.getbbox(badge2_text)
    b2_w = b2_bbox[2] - b2_bbox[0] + 32
    b2_h = b2_bbox[3] - b2_bbox[1] + 18
    
    badge_bottom_y = target_h - footer_h - 45
    
    # Draw title if provided
    if title:
        draw.text((target_w // 2, badge_bottom_y - 120), title.upper(), fill=(255, 255, 255), font=font_title, anchor="mm")
        b1_y = badge_bottom_y - 70
        b2_y = badge_bottom_y
    else:
        b1_y = badge_bottom_y - 55
        b2_y = badge_bottom_y
        
    # Draw Badge 1
    b1_x = (target_w - b1_w) // 2
    draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=14, fill=(15, 20, 28, 200), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), badge1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    
    # Draw Badge 2
    b2_x = (target_w - b2_w) // 2
    draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=14, fill=(15, 20, 28, 200), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b2_y + b2_h // 2 - 1), badge2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    
    # Save as high quality RGB JPEG
    out_rgb = img.convert("RGB")
    out_rgb.save(output_img_path, "JPEG", quality=95)
    print(f"Applied template: {output_img_path} ({out_rgb.size})")

if __name__ == "__main__":
    apply_template(
        input_img_path="media/instagram/6310_ranabaali_instagram.jpg",
        output_img_path="social_automation/test_template/6310_ranabaali_templated.jpg",
        target_w=1000,
        target_h=1500,
        language="Telugu",
        year="2026",
        genres="Action, Drama, Period",
        status_text="In Theatres Tomorrow",
        title="RANABAALI"
    )
