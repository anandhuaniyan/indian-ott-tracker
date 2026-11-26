"""
Update cineGuessData.js with correct poster_path values from the production DB.
Run from project root.
"""
import re

# Real paths from DB (title_lower -> path)
REAL_PATHS = {
    "manjummel boys":      "/bswrtewwthpsh6nABiqKevU4UBI.jpg",
    "aavesham":            "/k5RWPaNjgRcNvGoawYaQHQwyctI.jpg",
    "drishyam":            "/gIClWRv5OSe8rl5Koi0AeUcCZ9Z.jpg",
    "premalu":             "/uPpmBjY3znUqGY8kYwI5xvOrSc0.jpg",
    "bramayugam":          "/snQLwRrfQAl5YFKVefZq9Lbscki.jpg",
    "kumbalangi nights":   "/lJ3RvIirE2C7gdBKvPRaoQ3iCo2.jpg",
    "lucifer":             "/fXgY2RCzoIJPhPDoyKRjaaqjIZs.jpg",
    "minnal murali":       "/efetKFDyptrRpoHBb103Tg3Auw5.jpg",
    "thallumaala":         "/4Y1tcQqAiUkAbc6SUJgoP73sE5S.jpg",
    "2018":                "/uz9qc6lNGyqS2xvuXUfpJh2eP6b.jpg",
    "aadujeevitham":       None,  # not in DB
    "nna thaan case kodu": "/qd4dZuYRmgJtBQUm1E8zclAZXE4.jpg",
    "rrr":                 "/u0XUBNQWlOvrh0Gd97ARGpIkL0.jpg",
    "baahubali: the beginning": None,  # DB has different title
    "pushpa: the rise":    "/4DpNRjV7ITZ1GzCvrvCk86th0w.jpg",
    "kalki 2898 ad":       "/rstcAnBeCkxNQjNp3YXrF6IP1tW.jpg",
    "hanu-man":            "/m1zq48rWSXxplzoJR8YtbXWnnHM.jpg",
    "sita ramam":          "/t1O94ZBzsQXJihtVkrsStRLyUDR.jpg",
    "eega":                "/pX7fn4EZrg2YFlV4GNMIfHDOQZ6.jpg",
    "arjun reddy":         "/kHubDgL59I5hCn7ccBYvU7bKY1r.jpg",
    "uppena":              "/qO5ofw2mTJgDEguKBadZ7HyOyn.jpg",
    "maharshi":            "/vpLFrK2UitvZjHyzIUymGFlRpK5.jpg",
    "vikram":              "/774UV1aCURb4s4JfEFg3IEMu5Zj.jpg",
    "leo":                 "/2XUHC4lp3tDsgfFLFygNZ2x2Um9.jpg",
    "jailer":              "/eNDmfn1dsotncNmaBoppS6CJAL5.jpg",
    "kaithi":              "/hOF9CgPsy9aLr5GJEBESC8MEXFy.jpg",
    "ponniyin selvan: i":  "/zSNyZUeqDdii0doQ9970E90kCkb.jpg",
    "master":              "/wjbOlovDadOdPKkSAMohLCjbIsc.jpg",
    "96":                  "/nrVloCa2hCFOztRF1DZU2jnWIiQ.jpg",
    "pariyerum perumal":   None,  # not in DB
    "vada chennai":        "/12TfMF60mrh9Uo5MD98zKUkSQ9t.jpg",
    "meyaadha maan":       "/vmeqTtTbdTFcamhZD2LFxHf7kGc.jpg",
    "jawan":               "/jFt1gS4BGHlK8xt76Y81Alp4dbt.jpg",
    "stree 2":             "/nfnhwfUEFuSOxxf4jDdBlY6Lccw.jpg",
    "12th fail":           "/eebUPRI4Z5e1Z7Hev4JZAwMIFkX.jpg",
    "3 idiots":            None,  # not in DB
    "dangal":              "/cJRPOLEexI7qp2DKtFfCh7YaaUG.jpg",
    "andhadhun":           "/dy3K6hNvwE05siGgiLJcEiwgpdO.jpg",
    "tumbbad":             "/vzjZAKozbDplHWcQXbXo0APKxst.jpg",
    "gangs of wasseypur":  "/4nbvLoPDftqXV14w5Mv14iqgVrt.jpg",
    "sholay":              None,  # not in DB
    "article 15":          None,  # local path, skip
    "piku":                "/yo7EZWiLpLGhqs3YnlDGDBPjfTb.jpg",
    "brahmastra: part one – shiva": None,  # not in DB cleanly
    "k.g.f: chapter 1":   "/ltHlJwvxKv7d0ooCiKSAvfwV9tX.jpg",
    "kantara":             "/jIsKmkxMzdCZ0Ux1GVSnu8m6Na6.jpg",
    "777 charlie":         "/qArPmXH0aWsT3SEtYl8XrU2Oz48.jpg",
    "ulidavaru kandanthe": "/b7Ee4DKKhNVYNV84rovdqcWXjgt.jpg",
    "garuda gamana vrishabha vahana": "/5jWfzHXvqLllbsVL7bvV1UVTq8s.jpg",
    "gangs of wasseypur – part 2": "/4CVPyT10Cvw9BCgWNKXiRcXntuc.jpg",
    "dil chahta hai":      None,  # not in DB
    "lagaan":              None,  # not in DB
    "taare zameen par":    None,  # not in DB
    "queen":               "/h8Hqloge0eDaGD0F460Vbza7w2H.jpg",
    "vikramarkudu":        None,  # not in DB
    "jersey":              "/bU9q9yVtxeBiC0Do27CekHXNE6D.jpg",
    "mahanati":            "/5hwtlwoLdSpkoeusT0sf8qW5VFB.jpg",
    "angamaly diaries":    "/fwxgQakS3vUQIzgJMphQWHxAqr2.jpg",
    "malik":               "/kFBvlw5oiHghwqraQNhqpljsg91.jpg",
    "how old are you":     "/t9U6siIkUoARSktJhgSloTuIka0.jpg",
}

with open("frontend/src/games/cineGuessData.js", encoding="utf-8") as f:
    content = f.read()

# Replace each posterPath
updated = 0
removed = 0
for title_lower, real_path in REAL_PATHS.items():
    # Find entries by searching for title patterns near posterPath
    pass

# Better approach: parse entry blocks and replace posterPath per id
import re

def replace_poster(content, movie_id, new_path):
    """Replace posterPath in the entry with given id."""
    # Find the block for this id
    pattern = rf'(id:\s*"{re.escape(movie_id)}".*?posterPath:\s*)"[^"]*"'
    if new_path:
        replacement = rf'\1"{new_path}"'
    else:
        replacement = rf'\1null'
    new_content, n = re.subn(pattern, replacement, content, flags=re.DOTALL)
    return new_content, n

ID_PATH_MAP = {
    "manjummel-boys":          "/bswrtewwthpsh6nABiqKevU4UBI.jpg",
    "aavesham":                "/k5RWPaNjgRcNvGoawYaQHQwyctI.jpg",
    "drishyam":                "/gIClWRv5OSe8rl5Koi0AeUcCZ9Z.jpg",
    "premalu":                 "/uPpmBjY3znUqGY8kYwI5xvOrSc0.jpg",
    "bramayugam":              "/snQLwRrfQAl5YFKVefZq9Lbscki.jpg",
    "kumbalangi-nights":       "/lJ3RvIirE2C7gdBKvPRaoQ3iCo2.jpg",
    "lucifer":                 "/fXgY2RCzoIJPhPDoyKRjaaqjIZs.jpg",
    "minnal-murali":           "/efetKFDyptrRpoHBb103Tg3Auw5.jpg",
    "thallumaala":             "/4Y1tcQqAiUkAbc6SUJgoP73sE5S.jpg",
    "2018":                    "/uz9qc6lNGyqS2xvuXUfpJh2eP6b.jpg",
    "aadujeevitham":           None,
    "mark-antony-ml":          "/qd4dZuYRmgJtBQUm1E8zclAZXE4.jpg",
    "rrr":                     "/u0XUBNQWlOvrh0Gd97ARGpIkL0.jpg",
    "baahubali-the-beginning": None,
    "pushpa-the-rise":         "/4DpNRjV7ITZ1GzCvrvCk86th0w.jpg",
    "kalki-2898-ad":           "/rstcAnBeCkxNQjNp3YXrF6IP1tW.jpg",
    "hanu-man":                "/m1zq48rWSXxplzoJR8YtbXWnnHM.jpg",
    "sita-ramam":              "/t1O94ZBzsQXJihtVkrsStRLyUDR.jpg",
    "eega":                    "/pX7fn4EZrg2YFlV4GNMIfHDOQZ6.jpg",
    "arjun-reddy":             "/kHubDgL59I5hCn7ccBYvU7bKY1r.jpg",
    "uppena":                  "/qO5ofw2mTJgDEguKBadZ7HyOyn.jpg",
    "maharshi":                "/vpLFrK2UitvZjHyzIUymGFlRpK5.jpg",
    "vikram":                  "/774UV1aCURb4s4JfEFg3IEMu5Zj.jpg",
    "leo":                     "/2XUHC4lp3tDsgfFLFygNZ2x2Um9.jpg",
    "jailer":                  "/eNDmfn1dsotncNmaBoppS6CJAL5.jpg",
    "kaithi":                  "/hOF9CgPsy9aLr5GJEBESC8MEXFy.jpg",
    "ponniyin-selvan-1":       "/zSNyZUeqDdii0doQ9970E90kCkb.jpg",
    "master":                  "/wjbOlovDadOdPKkSAMohLCjbIsc.jpg",
    "96":                      "/nrVloCa2hCFOztRF1DZU2jnWIiQ.jpg",
    "pariyerum-perumal":       None,
    "vada-chennai":            "/12TfMF60mrh9Uo5MD98zKUkSQ9t.jpg",
    "rajini-murugan":          "/vmeqTtTbdTFcamhZD2LFxHf7kGc.jpg",
    "jawan":                   "/jFt1gS4BGHlK8xt76Y81Alp4dbt.jpg",
    "stree-2":                 "/nfnhwfUEFuSOxxf4jDdBlY6Lccw.jpg",
    "12th-fail":               "/eebUPRI4Z5e1Z7Hev4JZAwMIFkX.jpg",
    "3-idiots":                None,
    "dangal":                  "/cJRPOLEexI7qp2DKtFfCh7YaaUG.jpg",
    "andhadhun":               "/dy3K6hNvwE05siGgiLJcEiwgpdO.jpg",
    "tumbbad":                 "/vzjZAKozbDplHWcQXbXo0APKxst.jpg",
    "gangs-of-wasseypur":      "/4nbvLoPDftqXV14w5Mv14iqgVrt.jpg",
    "sholay":                  None,
    "article-15":              None,
    "piku":                    "/yo7EZWiLpLGhqs3YnlDGDBPjfTb.jpg",
    "brahmastra":              None,
    "kgf-chapter-1":           "/ltHlJwvxKv7d0ooCiKSAvfwV9tX.jpg",
    "kantara":                 "/jIsKmkxMzdCZ0Ux1GVSnu8m6Na6.jpg",
    "777-charlie":             "/qArPmXH0aWsT3SEtYl8XrU2Oz48.jpg",
    "ulidavaru-kandante":      "/b7Ee4DKKhNVYNV84rovdqcWXjgt.jpg",
    "garuda-gamana":           "/5jWfzHXvqLllbsVL7bvV1UVTq8s.jpg",
    "gangs-of-wasseypur-2":    "/4CVPyT10Cvw9BCgWNKXiRcXntuc.jpg",
    "dil-chahta-hai":          None,
    "lagaan":                  None,
    "taare-zameen-par":        None,
    "queen":                   "/h8Hqloge0eDaGD0F460Vbza7w2H.jpg",
    "vikramarkudu":            None,
    "jersey":                  "/bU9q9yVtxeBiC0Do27CekHXNE6D.jpg",
    "mahanati":                "/5hwtlwoLdSpkoeusT0sf8qW5VFB.jpg",
    "angamaly-diaries":        "/fwxgQakS3vUQIzgJMphQWHxAqr2.jpg",
    "malik":                   "/kFBvlw5oiHghwqraQNhqpljsg91.jpg",
    "how-old-are-you":         "/t9U6siIkUoARSktJhgSloTuIka0.jpg",
}

total = 0
for movie_id, path in ID_PATH_MAP.items():
    content, n = replace_poster(content, movie_id, path)
    if n:
        total += n
        status = path if path else "null"
        print(f"  Updated {movie_id}: {status}")
    else:
        print(f"  SKIPPED (not matched): {movie_id}")

with open("frontend/src/games/cineGuessData.js", "w", encoding="utf-8") as f:
    f.write(content)

print(f"\nDone. {total} replacements made.")
