import pathlib, re, shutil
p = pathlib.Path("/config/configuration.yaml")
text = p.read_text()
new = re.sub(r"\n(?:#[^\n]*\n)*http:\n(?:[ \t]+[^\n]*\n?)*", "\n", text)
if new == text:
    print("no http: block, nothing changed")
else:
    shutil.copy2(p, "/config/configuration.yaml.before-http-cleanup")
    p.write_text(new.rstrip() + "\n")
    print("removed the http: block; copy at configuration.yaml.before-http-cleanup")
