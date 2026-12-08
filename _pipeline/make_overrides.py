"""Reviewed corrections to picks, captions, labels and framing (from visual inspection of every asset)."""
import json
from pathlib import Path

here = Path(__file__).parent
picks = json.load(open(here / "picks.json", encoding="utf-8"))
for ch, scene, row in [
    (3, 5, [399, 24, 36]), (6, 3, ["D:wimp", 31]), (6, 5, ["D:underground", 30]), (6, 9, ["D:axion_cavity", 437]),
    (6, 10, ["D:axion_tuning", 680]), (6, 12, [455, 1229]), (10, 7, ["D:seeds", 156]), (4, 10, [157, "D:acoustic"]),
    (10, 10, [1295, 960, 1435]), (4, 9, [484, 491]), (10, 7, [156, 488]), (10, 8, ["D:seeds", 1448]),
    (10, 9, [957, 1431, 1455]), (10, 11, [1445, 435, 676, 681]), (8, 14, [714, 763, 1264]),
]:
    picks[str(ch)][scene - 1] = row
DROP = {1387, 1255, 1182, 1161, 1228, 1316, 1318, 1409, 1265, 1267, 1291}
for rows in picks.values():
    for i, row in enumerate(rows):
        rows[i] = [p for p in row if p not in DROP]
if (here / "rights.json").exists():          # licensing clean-up, applied last
    rights = json.load(open(here / "rights.json"))
    for ch, scene, row in rights["rows"]:
        picks[str(ch)][scene - 1] = row
    for rows in picks.values():
        for i, row in enumerate(rows):
            rows[i] = [p for p in row if p not in rights["remove"]]
# second visual review of the finished film: near-identical pictures, a logo graphic, a clip with
# burned-in text, and ESA-first joint credits
for ch, scene, row in [(1, 12, ["D:composition", 970]), (5, 2, [623, 613, 607]), (5, 9, [551, 546, 626]),
                       (6, 7, ["D:collider", 645]), (6, 12, [455, "D:pbh"]), (10, 7, [9001, "D:inflation"]),
                       (10, 9, [1431, 1455]), (12, 2, [507, 509])]:
    picks[str(ch)][scene - 1] = row
(here / "picks.json").write_text("{\n" + ",\n".join(f'"{k}": [\n ' + ",\n ".join(json.dumps(r) for r in v) + "\n]" for k, v in picks.items()) + "\n}\n", encoding="utf-8")

ov = {}


def put(ids, **kw):
    for i in ids:
        ov.setdefault(str(i), {}).update(kw)


# keep whole frame (diagrams, annotated images, all-sky maps)
put([94, 96, 240, 181, 241, 184, 183, 186, 187, 188, 182, 253, 252, 257, 259, 26, 264, 570, 515, 484, 157, 156, 540, 538, 593, 551, 626,
     546, 136, 550, 142, 566, 646, 645, 431, 667, 669, 749, 751, 782, 792, 725, 726, 766, 764, 769, 767, 262, 765, 768, 805, 836, 842,
     833, 910, 921, 928, 926, 935, 936, 969, 988, 990, 957, 489, 1040, 671, 1148, 835, 230, 714, 1023, 1359, 603, 158, 155, 486, 488,
     491, 743, 433, 189, 623, 1088], fit=True)

art = "Artist’s impression"
put([672, 1139, 1141, 1144, 718, 713, 753, 1087, 626, 723, 981, 886], type=art)
put([314, 26, 230, 640], type="Illustration")
put([461, 465, 515, 480, 460, 516, 517, 518, 519, 570, 571, 568, 134, 136, 135, 521, 636], type="Observation with mass or gas overlay")
put([465], type="")
put([859, 860, 864, 865, 935, 936, 489], type="Data map")
put([956, 957], type="Visualisation of observations")
put([862], type="Artistic composite")
put([478, 475, 42, 457, 514, 970, 40], type="")

put([156], caption="Planck map of the cosmic microwave background, with features under study", fit=True)
put([1183, 1286, 1295, 1229, 1431, 1435], type="Computer simulation")
put([1448, 1445], type="Artist’s impression")
put([1448], caption="The cosmic web, in an artist’s rendering of a simulation")
put([488], caption="Planck all-sky map of matter, inferred from the microwave background", fit=True)
put([1455], caption="A NASA supercomputer used for scientific simulations")
put([957], caption="The Hyperion proto-supercluster compared with a massive galaxy cluster")
put([1229], caption="Simulation of gas around two spiralling supermassive black holes")
put([1286], caption="Flight through a simulated cosmic web")
put([1295], caption="Simulation of an early galaxy forming (MACS1149-JD1)", se=30.5)
put([1270, 1271, 1268], type="Data map")
put([1320, 1407], type="Animation")
put([9001, 9002, 9003, 9004], fit=True)
put([42], caption="Chandra’s first X-ray image of the centre of Andromeda")
put([475], caption="Merging hot gas in galaxy cluster Abell 2125, seen by Chandra")
put([478], caption="Hot gas in the Perseus cluster (processed Chandra X-ray data)")
put([110], caption="A galaxy seen across several kinds of light")
put([317], caption="Solar system montage from spacecraft images", type="Montage")
put([332], caption="Neptune, seen by Voyager 2")
put([171], caption="Exhibit about Edwin Hubble at NASA Kennedy")
put([38], caption="The Andromeda galaxy")
put([482], caption="Bullet Cluster: hot gas in pink, lensing mass in blue", type="")
put([457], caption="Faint intracluster starlight in Abell 2744")
put([480], caption="A massive cluster weighed by lensing (mass shown in blue)")
put([671], caption="Distances of known microlensing planets across the Milky Way")
put([682], caption="Alpha Magnetic Spectrometer particle detector on the Space Station")
put([1383], caption="Alpha Magnetic Spectrometer being prepared at NASA Kennedy")
put([1008, 1406], caption="Roman observatory in a clean room at NASA Goddard")
put([1010], caption="Engineers with Roman at NASA Goddard")
put([786], caption="The Milky Way above an ESO observatory in Chile")
put([1130, 1133, 1124], caption="The night sky from the International Space Station")
put([1131, 1128, 1135, 1119], caption="Night view from the International Space Station")
put([1139], caption="A possible Milky Way–Andromeda encounter, 3.75 billion years ahead")
put([1141], caption="A possible Milky Way–Andromeda encounter, 4 billion years ahead")
put([1144], caption="A possible merged galaxy, 7 billion years ahead")
put([1080], caption="LISA Pathfinder, a precursor test mission for LISA")
put([1401], caption="Roman (then called WFIRST), concept rendering")
put([1359], caption="ESO and CERN cooperation graphic")
put([209], caption="Supernova 1987A region in the Large Magellanic Cloud")
# final labelling pass (from the full caption review)
put([1175, 1176, 1214, 1213, 1242, 1278], type="Animation")
put([1292], type="Artist’s impression")
put([140, 1441], type="Observation with mass or gas overlay")
put([355], caption="Spiral galaxy Messier 83")
put([399], caption="Evening sky over Paranal Observatory")
put([995, 993, 992], caption="Nancy Grace Roman visiting the Webb telescope at NASA Goddard")
put([1305], caption="Roman during launch preparations")
put([1304], caption="Roman arriving for launch processing at NASA Kennedy")
put([1145], caption="Galaxies in a Webb survey field (CEERS)")
put([380], caption="The Whirlpool Galaxy, M51")
(here / "overrides.json").write_text(json.dumps(ov, indent=1, ensure_ascii=False), encoding="utf-8")
print("overrides:", len(ov))
