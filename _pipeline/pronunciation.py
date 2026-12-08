"""Pronunciation respellings applied to text sent to the voice engine only.

Subtitles and the written script keep the correct spelling.
Each entry: written form -> (spoken respelling, human-readable guide)
Longer keys are applied first.
"""
import re

LEXICON = {
    "Subrahmanyan Chandrasekhar": ("Soobra-mahnyun Chundra-shaykar", "soo-bruh-MAHN-yun chun-druh-SHAY-kar"),
    "Chandrasekhar": ("Chundra-shaykar", "chun-druh-SHAY-kar"),
    "Valérie de Lapparent": ("Valerie de Lappa-rahn", "va-lay-REE duh la-pa-RAHN"),
    "Georges Lemaître": ("Zhorzh Le Mettra", "zhorzh luh-MET-ruh"),
    "Hubble–Lemaître": ("Hubble Le Mettra", "HUB-ul luh-MET-ruh"),
    "Lemaître": ("Le Mettra", "luh-MET-ruh"),
    "Laniakea": ("Lahnia-kay-uh", "LAH-nee-uh-KAY-uh"),
    "quintessence": ("quin-tessence", "kwin-TESS-unce"),
    "WIMPs": ("wimps", "wimps"),
    "WIMP": ("wimp", "wimp"),
    "axions": ("axe-ee-ons", "AK-see-onz"),
    "Axions": ("Axe-ee-ons", "AK-see-onz"),
    "axion": ("axe-ee-on", "AK-see-on"),
    "Axion": ("Axe-ee-on", "AK-see-on"),
    "DESI": ("Dessy", "DESS-ee"),
    "Einasto": ("Ay-nahsto", "AY-nah-sto"),
    "Cepheids": ("Sefiids", "SEF-ee-idz"),
    "Cepheid": ("Sefiid", "SEF-ee-id"),
    "Peccei": ("Petchay", "peh-CHAY"),
    "XRISM": ("crism", "KRIZ-um"),
    "Tycho Brahe": ("Teeko Brah-hay", "TEE-ko BRAH-hay"),
    "Príncipe": ("Prinsipay", "PRIN-si-pay"),
    "Boötes": ("Bo-oh-teez", "boh-OH-teez"),
    "Zel'dovich": ("Zeldovitch", "zel-DOH-vitch"),
    "Pogosyan": ("Pogo-syahn", "po-go-SYAHN"),
    "PandaX": ("Panda X", "PAN-duh ex"),
    "XENONnT": ("Zeenon N T", "ZEE-non en tee"),
    "LUX-ZEPLIN": ("Lux Zeppelin", "lux ZEP-uh-lin"),
    "KATRIN": ("Katrin", "KAT-rin"),
    "MicroBooNE": ("Micro Boon", "MY-kro boon"),
    "DAMA": ("Dahma", "DAH-muh"),
    "OGLE": ("Oh-gull", "OH-gul"),
    "Type Ia": ("Type one A", "type one-AY"),
    "supernovae": ("supernovee", "SOO-per-NOH-vee"),
    "Supernovae": ("Supernovee", "SOO-per-NOH-vee"),
    "novae": ("no-vee", "NOH-vee"),
    "Baade": ("Bahduh", "BAH-duh"),
    "Johannes": ("Yohahnus", "yo-HAH-nus"),
    "MOND": ("Mahnd", "mahnd"),
    "stretched minute": ("stretched mynewt", "stretched my-NEWT (tiny)"),
    "involved is minute": ("involved is mynewt", "involved is my-NEWT (tiny)"),
    "follows lives": ("follows livz", "follows livz (verb)"),
    "Jaan": ("Yahn", "yahn"),
    "Wilczek": ("Wilchek", "WIL-chek"),
    "Suprime-Cam": ("Soo-prime Cam", "soo-PRIME cam"),
    "Tololo": ("Toh-lolo", "toh-LOH-lo"),
    "Abell 370": ("Abell three seventy", "AY-bel three seventy"),
    "L2": ("L two", "el two"),
    "NGC 6505": ("N G C sixty-five oh five", "en-jee-see sixty-five oh five"),
    "SMACS 0723": ("Smacks oh seven two three", "smaks oh seven two three"),
    "COSMOS-Web": ("Cosmos Web", "KOZ-moss web"),
    "COSMOS": ("Cosmos", "KOZ-moss"),
    "IllustrisTNG": ("Illustris T N G", "il-LUS-tris tee-en-jee"),
    "SPHEREx": ("Sphere X", "SFEER-ex"),
    "LISA": ("Leesa", "LEE-suh"),
    "BOOMERanG": ("Boomerang", "BOO-muh-rang"),
    "WMAP": ("double-you map", "DUB-ul-yoo map"),
    "COBE": ("Co-bee", "KOH-bee"),
    "Mordehai": ("Mor-deh-high", "MOR-deh-high"),
    "Yahil": ("Ya-heel", "ya-HEEL"),
    "Thonnard": ("Tonnard", "TON-ard"),
    "Jan Oort": ("Yahn Ort", "yahn ORT"),
    "Oort": ("Ort", "ort"),
    "Lambda CDM": ("Lambda C D M", "LAM-duh see-dee-em"),
    "DF2": ("D F two", "dee-eff-two"),
    "High-z": ("High zee", "high zee"),
    "letter z": ("letter zee", "zee"),
    "redshift as the letter z": ("redshift as the letter zee", "zee"),
    "written w,": ("written double-you,", "DUB-ul-yoo"),
    "Requires w to": ("Requires double-you to", "DUB-ul-yoo"),
    "requires w to": ("requires double-you to", "DUB-ul-yoo"),
    "has w exactly": ("has double-you exactly", "DUB-ul-yoo"),
    "theories, w differs": ("theories, double-you differs", "DUB-ul-yoo"),
    "allow w to": ("allow double-you to", "DUB-ul-yoo"),
}

_PATTERNS = [
    (re.compile(r"(?<![\w])" + re.escape(k) + r"(?![\w])"), v[0])
    for k, v in sorted(LEXICON.items(), key=lambda kv: -len(kv[0]))
]


def spoken(text: str) -> str:
    for pat, rep in _PATTERNS:
        text = pat.sub(rep, text)
    return text.replace("—", ", ").replace("–", " ")


def write_guide(path):
    rows = ["# Pronunciation Guide", "",
            "Respellings are applied only to the text sent to the voice engine. The script and subtitles keep correct spellings.", "",
            "| Written | Say | Respelling sent to voice engine |", "|---|---|---|"]
    for k, (resp, guide) in LEXICON.items():
        if " w" in k or k.startswith("w") or "letter" in k:
            continue
        rows.append(f"| {k} | {guide} | {resp} |")
    rows += ["", "Symbols: the redshift letter *z* is spoken “zee”; the equation-of-state letter *w* is spoken “double-u”.",
             "Years and large numbers are written out in words in the script so they are read naturally.",
             "Names with several accepted pronunciations (for example Zwicky) use the common English-language form."]
    open(path, "w", encoding="utf-8").write("\n".join(rows) + "\n")
