import re
text = open(r'C:\Users\anadh\.gemini\antigravity-ide\brain\929434d9-d78c-4278-b588-395f48021b83\.system_generated\steps\1952\content.md', encoding='utf-8').read()
for m in re.findall(r'<meta property="og:image" content="([^"]+)"', text):
    print("og:image:", m)
for m in re.findall(r'https://[^"]+poster[^"]+', text):
    print("poster:", m)
