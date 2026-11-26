import subprocess
import json
import os

cmd = "Get-Content scripts/export_metadata_for_rework.py | docker exec -i indian_ott_api python -"
proc = subprocess.run(["powershell", "-Command", cmd], capture_output=True, text=True, encoding="utf-8")

output = proc.stdout
start_tag = "METADATA_JSON_START"
end_tag = "METADATA_JSON_END"

if start_tag in output and end_tag in output:
    s = output.index(start_tag) + len(start_tag)
    e = output.index(end_tag)
    clean_json = output[s:e].strip()
    data = json.loads(clean_json)
    os.makedirs("social_automation/templated_creatives", exist_ok=True)
    with open("social_automation/templated_creatives/metadata_for_rework.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Saved metadata for {len(data)} movies to social_automation/templated_creatives/metadata_for_rework.json")
else:
    print("Error getting metadata:")
    print("STDOUT:", output[:500])
    print("STDERR:", proc.stderr[:500])
