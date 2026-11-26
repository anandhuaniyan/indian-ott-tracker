import json
from pathlib import Path
from PIL import Image

src_dir = Path(r"C:/Users/anadh/Development/indian-ott-tracker/social_automation/providers/generated/12301_Baththa")
 dst_dir = Path(r"C:/Users/anadh/Development/indian-ott-tracker/social_automation/generated/12301_Baththa")

dst_dir.mkdir(parents=True, exist_ok=True)

for f in src_dir.iterdir():
    if f.suffix.lower() == '.jpg':
        img = Image.open(f)
        png_path = dst_dir / (f.stem + '.png')
        img.save(png_path, format='PNG')
    elif f.name == 'generation_report.json':
        data = json.load(open(f, 'r'))
        # Update paths to point to png files
        data['instagram_path'] = str(dst_dir / 'instagram.png')
        data['pinterest_path'] = str(dst_dir / 'pinterest.png')
        # Ensure dimensions are correct (optional, kept same)
        json.dump(data, open(dst_dir / 'generation_report.json', 'w'), indent=2)
