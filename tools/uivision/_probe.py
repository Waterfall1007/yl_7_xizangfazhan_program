import importlib.util
for m in ["cairosvg", "svglib", "reportlab", "rsvg", "PIL", "lxml"]:
    print(m, "->", "OK" if importlib.util.find_spec(m) else "missing")
