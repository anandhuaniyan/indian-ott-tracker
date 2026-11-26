python -c "
from PIL import Image, ImageDraw, ImageFont
import os

def _get_fonts(target_w: int):
    win_reg = r'C:\Windows\Fonts\segoeui.ttf'
    win_bold = r'C:\Windows\Fonts\segoeuib.ttf'
    badge_size = 25 if target_w == 1000 else 27
    footer_size = 23 if target_w == 1000 else 25
    return ImageFont.truetype(win_reg, badge_size), ImageFont.truetype(win_bold, footer_size)

def render_templated_clean(im_path, out_path, target_w, target_h, language, year, genres, status_text, badge_pos='bottom', crop_bias='center'):
    img = Image.open(im_path).convert('RGBA')
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        if crop_bias == 'top':
            top = 0
        elif crop_bias == 'bottom':
            top = src_h - new_h
        else:
            top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))

    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Gradient vignette
    vignette = Image.new('RGBA', (target_w, target_h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(vignette)
    
    if badge_pos == 'top':
        # Top subtle vignette
        v_h = int(target_h * 0.22)
        for y in range(v_h):
            alpha = int(180 * (1.0 - y / v_h) ** 1.3)
            v_draw.line([(0, y), (target_w, y)], fill=(10, 12, 16, alpha))
    else:
        # Bottom vignette
        v_h = int(target_h * 0.30)
        v_start_y = target_h - v_h
        for y in range(v_h):
            alpha = int(210 * (y / v_h) ** 1.3)
            v_draw.line([(0, v_start_y + y), (target_w, v_start_y + y)], fill=(10, 12, 16, alpha))

    img = Image.alpha_composite(img, vignette)
    draw = ImageDraw.Draw(img)
    font_badge, font_footer = _get_fonts(target_w)

    # Footer Bar
    footer_h = 50 if target_w == 1000 else 56
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text((target_w // 2, target_h - footer_h // 2), 'OTT Tracker • otttracker.in', fill=(240, 245, 255), font=font_footer, anchor='mm')

    # Badges
    b1_text = f'[ {language} • {year} • {genres} ]'
    b2_text = f'[ {status_text} ]'

    b1_bbox = font_badge.getbbox(b1_text)
    b1_w = b1_bbox[2] - b1_bbox[0] + 32
    b1_h = b1_bbox[3] - b1_bbox[1] + 16

    b2_bbox = font_badge.getbbox(b2_text)
    b2_w = b2_bbox[2] - b2_bbox[0] + 32
    b2_h = b2_bbox[3] - b2_bbox[1] + 16

    b1_x = (target_w - b1_w) // 2
    b2_x = (target_w - b2_w) // 2

    if badge_pos == 'top':
        b1_y = 36 if target_w == 1000 else 40
        b2_y = b1_y + b1_h + 12
    else:
        b2_y = target_h - footer_h - 38
        b1_y = b2_y - b1_h - 12

    draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=12, fill=(15, 20, 28, 220), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor='mm')

    draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=12, fill=(15, 20, 28, 220), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor='mm')

    img.convert('RGB').save(out_path, quality=95)
    print('Generated:', out_path)

# Padayaatra (Title at bottom -> Badges at top!)
render_templated_clean('media/posters/tmdb/movie-50639.jpg', 'tmp/padayaatra_clean_ig.jpg', 1080, 1350, 'Malayalam', '2026', 'Drama', 'In Theatres Dec 04', badge_pos='top', crop_bias='bottom')
render_templated_clean('media/posters/tmdb/movie-50639.jpg', 'tmp/padayaatra_clean_pin.jpg', 1000, 1500, 'Malayalam', '2026', 'Drama', 'In Theatres Dec 04', badge_pos='top', crop_bias='center')

# The Hangover Cure (Title at top -> crop_bias='top' so THE is never cut, and badges at bottom below CURE)
render_templated_clean('media/posters/tmdb/movie-50451.jpg', 'tmp/the_hangover_cure_clean_ig.jpg', 1080, 1350, 'Hindi', '2026', 'Drama', 'In Theatres Nov 24', badge_pos='bottom', crop_bias='top')
render_templated_clean('media/posters/tmdb/movie-50451.jpg', 'tmp/the_hangover_cure_clean_pin.jpg', 1000, 1500, 'Hindi', '2026', 'Drama', 'In Theatres Nov 24', badge_pos='bottom', crop_bias='center')
"