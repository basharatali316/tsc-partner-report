"""Illustrated field ID guide: what gem-bearing rock looks like (Wikimedia Commons photos, licences/credits retained)."""
import json, base64, html
from PIL import Image
import io
SC="/tmp/claude-0/s/576500582953/scratchpad/gems/"; O="/home/user/tsc-partner-report/gb-gemstone-prospectivity/final/field_guide/"
M={i:m for i,m in enumerate(json.load(open(SC+"meta.json")))}
SECT=[("1. In the outcrop: how to recognise a pegmatite (the host rock of aquamarine, tourmaline and topaz)",[
 (6,"Pegmatite dyke cutting granite","A pale band, much coarser-grained than the rock either side, with black tourmaline (schorl) crystals. <b>This is what to look for at the outcrop points:</b> pale stripes or veins, 10 cm to several metres wide, standing out against darker gneiss or granite. Road cuts show them best.","Robledo de Chavela, Spain"),
 (4,"Graphic granite (feldspar + quartz intergrowth)","A cut slab with 'writing-like' grey quartz in pink-white feldspar. Very common in the outer zones of pegmatites. Not a gem itself, but it tells you that you are in a pegmatite: follow it inwards toward the core.","White Elephant pegmatite, South Dakota, USA"),
 (3,"Pegmatite with black tourmaline and red garnet","White feldspar-quartz rock with black schorl and small red garnets. Schorl and garnet are the most common 'indicator' minerals; coloured (green, blue, pink) tourmaline is rarer and suggests a more evolved, gem-bearing pegmatite.","Crabtree pegmatite, North Carolina, USA"),
 (2,"Cleavelandite (platy albite feldspar)","White, bladed, sugary feldspar. Cleavelandite together with lepidolite (lilac mica) marks the evolved inner zone where gem pockets form. If you see it, search nearby for cavities (pockets) with clay and loose crystals.","Navegadora, Brazil"),
]),
("2. Gems you could find: real specimens from Baltistan and Gilgit-Baltistan",[
 (0,"Aquamarine (beryl), Shigar Valley","Six-sided prism, sea-blue to blue-green, glassy. Hardness 7.5-8 (steel will not scratch it). In the field crystals are often cloudy or broken, and only the clear parts are gem quality.","Shigar Valley, Baltistan"),
 (8,"Aquamarine with spessartine garnet, Shigar Valley","Long pale-blue beryl prism with small orange-red spessartine garnets. Garnet on beryl is typical of the Shigar and Braldu pocket pegmatites.","Shigar Valley, Skardu, Baltistan"),
 (1,"Aquamarine on muscovite with black schorl, Alchuri","Clear-blue beryl crystals sitting on golden 'books' of muscovite mica, with black tourmaline. This is how a pocket looks when opened: crystals growing into a cavity lined with mica and feldspar.","Alchuri pegmatites, Shigar, Baltistan"),
 (10,"Topaz with muscovite, Chamachhu (Haramosh)","Champagne-brown, glassy, very hard (8) and heavy. It forms prisms with a perfect cleavage across the length. Topaz is the target gem in the Hushe and Haiderabad areas.","Chamachhu pegmatites, Haramosh, Skardu"),
 (11,"Colourless topaz crystals, Pakistan","Clear to white topaz is the most common colour. It is easily confused with quartz, but topaz is denser: in the specific-gravity test topaz reads about 3.5 and quartz 2.65.","Pakistan (locality not specified)"),
 (12,"Blue tourmaline (indicolite) with cleavelandite, Chamachhu","A blue-green striated tourmaline prism on white cleavelandite and quartz. Coloured tourmaline in cleavelandite marks the gem-bearing core zone.","Chamachhu pegmatites, Haramosh, Skardu"),
]),
("3. The ruby/spinel belt: marble-hosted gems (Hunza type; the Shigar-Ghanche 'ruby belt' targets)",[
 (7,"Ruby in white marble, Hunza","A pink-red hexagonal corundum crystal in coarse white marble. Look for bands of white or grey marble with phlogopite mica, and use a UV lamp: ruby glows bright red.","Hunza Valley, Gilgit-Baltistan"),
 (9,"Spinel in marble, Hunza","Violet-pink octahedral spinel crystals with calcite and dolomite. They form in the same marbles as ruby.","Hunza Valley, Gilgit-Baltistan"),
]),
]
def img64(i):
    im=Image.open(SC+f"{i:02d}.jpg").convert("RGB"); im.thumbnail((900,700)); b=io.BytesIO(); im.save(b,"JPEG",quality=82); return base64.b64encode(b.getvalue()).decode()
cards=""
for title,items in SECT:
    cards+=f"<h2>{html.escape(title)}</h2><div class='grid'>"
    for i,cap,txt,loc in items:
        m=M[i]
        cards+=(f"<div class='card'><img src='data:image/jpeg;base64,{img64(i)}'><h3>{html.escape(cap)}</h3><p>{txt}</p><p class='loc'>Specimen locality: {html.escape(loc)}</p>"
                f"<p class='cr'>Photo: {html.escape(m['artist'])}, {html.escape(m['lic'])}, via Wikimedia Commons: {html.escape(m['page'])}</p></div>")
    cards+="</div>"
page=f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Field ID guide - gem-bearing rocks of Baltistan</title><style>
body{{font:11pt system-ui,sans-serif;margin:18mm 14mm;color:#222}}h1{{font-size:20pt;margin:0}}h2{{font-size:13pt;border-bottom:2px solid #2a6;padding-bottom:3px;margin-top:18px;page-break-after:avoid}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.card{{border:1px solid #ccc;border-radius:6px;padding:8px;page-break-inside:avoid}}
.card img{{width:100%;height:230px;object-fit:contain;background:#f3f3f3}}h3{{font-size:11pt;margin:6px 0 3px}}p{{margin:3px 0;font-size:9.5pt}}.loc{{color:#264;font-weight:600}}.cr{{font-size:7.5pt;color:#777;word-break:break-all}}
.box{{background:#fff7e0;border:1px solid #e0c060;padding:8px;border-radius:6px;font-size:9.5pt}}</style></head><body>
<h1>Field ID guide: gem-bearing rocks of Baltistan</h1><p>A companion to the Baltistan waypoints and the easy-bedrock outcrop points (GB gemstone prospectivity study, 2026-12-05).</p>
<div class="box"><b>Read this first.</b> These are reference photographs of museum and collection specimens and of outcrops elsewhere. They are <b>not</b> photographs of the study's waypoints: nobody has visited those points yet. Use them to recognise the rock types and minerals in the field. Field specimens are usually smaller, broken, dusty and weathered. Wet the rock and use a 10x lens.</div>
{cards}
<h2>4. Quick field checklist at each outcrop</h2><p>1) Is there a <b>pale, coarse-grained band</b> (pegmatite) or a <b>white marble band</b>? 2) Look for indicators: black schorl, red garnet, books of mica, lilac lepidolite, platy cleavelandite. 3) Look for <b>cavities (pockets)</b> lined with clay or crystals, and check the scree below the band for loose crystals. 4) Test any candidate: hardness (does steel scratch it?), dichroscope, then specific gravity at base. 5) Photograph each find with a scale and the waypoint ID, then bag and label it.</p>
<p class="cr">All photographs are reused under the licences shown (CC0, public domain, CC BY, CC BY-SA). The CC BY-SA images remain under CC BY-SA. Captions and field notes were written for this study.</p>
</body></html>"""
open(O+"GB_Baltistan_gem_rock_field_ID_guide.html","w").write(page)
