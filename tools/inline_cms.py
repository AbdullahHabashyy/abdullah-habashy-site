"""Copies content/*.json into index.html as the built-in fallback, then writes ar/index.html.
Run after editing content/*.json:  python3 tools/inline_cms.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
names = ["settings", "home", "scope", "work", "ai", "process", "career", "skills"]
data = {n: json.load(open(os.path.join(ROOT, "content", n + ".json"), encoding="utf-8")) for n in names}
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
p = os.path.join(ROOT, "index.html")
s = open(p, encoding="utf-8").read()
new = "const CMS0=/*CMS0*/" + blob + "/*CMS0*/;"
if "/*CMS0*/" in s:
    s = re.sub(r"const CMS0=/\*CMS0\*/.*?/\*CMS0\*/;", lambda m: new, s, flags=re.S)
else:
    s = s.replace("const boot=()=>{draw();fromHash()};", new + "\nconst boot=()=>{draw();fromHash()};", 1)
open(p, "w", encoding="utf-8").write(s)
ar = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1) if '<base href="../">' not in s else s
open(os.path.join(ROOT, "ar", "index.html"), "w", encoding="utf-8").write(ar)
print("inlined", len(blob), "chars; ar/index.html written")
