import markdown, re, os, base64, io
from PIL import Image
F="/home/user/tsc-partner-report/gb-gemstone-prospectivity/final/"
md=open(F+"GB_GEMSTONE_PROSPECTIVITY_REPORT.md").read()
def img(m):
    alt,src=m.group(1),m.group(2); p=os.path.normpath(os.path.join(F,src))
    im=Image.open(p).convert("RGB"); im.thumbnail((1700,1700)); b=io.BytesIO(); im.save(b,"JPEG",quality=82)
    return f'<img alt="{alt}" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'
out=[];prev=""
islist=lambda l: re.match(r"^\s*(-|\d+\.) ",l) is not None
for l in md.split("\n"):
    l=re.sub(r"^  (- |\d+\. )",r"    \1",l)
    if islist(l) and prev.strip() and not islist(prev) and not prev.startswith("|"): out.append("")
    out.append(l); prev=l
md="\n".join(out)
md=re.sub(r"!\[([^\]]*)\]\(([^)]+)\)",img,md)
html=markdown.markdown(md,extensions=["tables","sane_lists"])
css="""body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:9.6pt;line-height:1.38;color:#1a1a1a}
h1{font-size:19pt;color:#0b3d5c;margin-bottom:2px}h2{font-size:14pt;color:#0b3d5c;border-bottom:1.5px solid #0b3d5c;padding-bottom:2px;margin-top:20px;page-break-after:avoid}
h3{font-size:11.5pt;color:#1d5f86;page-break-after:avoid}table{border-collapse:collapse;width:100%;font-size:7.6pt;margin:6px 0;page-break-inside:auto}
th{background:#0b3d5c;color:#fff;padding:3px 4px;text-align:left}td{border-bottom:1px solid #ccc;padding:2.5px 4px;vertical-align:top}tr:nth-child(even) td{background:#f3f6f8}
img{width:100%;margin-top:6px;page-break-inside:avoid}em{color:#444}blockquote{border-left:4px solid #c0392b;background:#fdf2f0;margin:8px 0;padding:6px 10px}
code{font-size:8pt;background:#eef;padding:0 2px}hr{border:0;border-top:1px solid #bbb}"""
doc=f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{html}</body></html>"
open("report.html","w").write(doc)
print("html written")
