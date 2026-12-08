"""Pronunciation respellings applied to text sent to the voice engine only.

Subtitles and the written script keep the correct spelling.
Each entry: written form -> (spoken respelling, human-readable guide)
Longer keys are applied first.
"""
import re

LEXICON = {
    "Subrahmanyan Chandrasekhar": ("Soobra-mahnyun Chundra-shaykar", "soo-bruh-MAHN-yun chun-druh-SHAY-kar"),
    "Chandrasekhar": ("Chundra-shaykar", "chun-druh-SHAY-kar"),
    "Lemaître": ("Le Mettra", "luh-MET-ruh"),
    "Hubble–Lemaître": ("Hubble Le Mettra", "HUB-ul luh-MET-ruh"),
    "Schwarzschild": ("Shvartz-shilt", "SHVARTS-shilt"),
    "Pääbo": ("Payboh", "PAY-boh"),
    "Andrea Ghez": ("Andrea Gez", "an-DRAY-uh GEZ"),
    "Genzel": ("Gentsel", "GEN-tsel"),
    "Hertzsprung": ("Herts-sprung", "HERTS-sprung"),
    "Laniakea": ("Lahnia-kay-uh", "LAH-nee-uh-KAY-uh"),
    "Cepheids": ("Sefiids", "SEF-ee-idz"),
    "Cepheid": ("Sefiid", "SEF-ee-id"),
    "Tiktaalik": ("Tik-tah-lick", "tik-TAH-lik"),
    "Chicxulub": ("Chick-shoo-loob", "CHIK-shuh-loob"),
    "Ediacaran": ("Edy-ack-aran", "ee-dee-AK-uh-run"),
    "Ediacara": ("Edy-ack-ara", "ee-dee-AK-uh-ruh"),
    "Denisovans": ("Deh-nee-sovans", "deh-NEE-suh-vunz"),
    "Denisovan": ("Deh-nee-sovan", "deh-NEE-suh-vun"),
    "Neanderthals": ("Nee-ander-thalls", "nee-AN-der-thawlz"),
    "Neanderthal": ("Nee-ander-thall", "nee-AN-der-thawl"),
    "Archean": ("Ar-kee-un", "ar-KEE-un"),
    "Hadean": ("Hay-dee-un", "HAY-dee-un"),
    "Yucatán": ("Yoo-ka-tahn", "yoo-kuh-TAHN"),
    "Arrokoth": ("Arro-koth", "AR-uh-koth"),
    "Kamiokande": ("Kamee-oh-kahn-day", "kah-mee-oh-KAHN-deh"),
    "Super-Kamiokande": ("Super Kamee-oh-kahn-day", "SOO-per kah-mee-oh-KAHN-deh"),
    "Penzias": ("Pen-zee-us", "PEN-zee-us"),
    "Sagittarius": ("Sadji-tair-ee-us", "saj-ih-TAIR-ee-us"),
    "Betelgeuse": ("Beetle-juice", "BEE-tul-joos"),
    "Alpher": ("Al-fer", "AL-fer"),
    "Gamow": ("Gam-off", "GAM-off"),
    "Sakharov": ("Sakha-rof", "SAH-kuh-rof"),
    "Starobinsky": ("Staro-bin-ski", "star-oh-BIN-skee"),
    "Zwicky": ("Zwicky", "ZWIK-ee"),
    "Jebel Irhoud": ("Jebel Ear-hood", "JEB-el eer-HOOD"),
    "Laetoli": ("Lay-toe-lee", "lay-TOH-lee"),
    "Pilbara": ("Pil-bara", "PIL-bar-uh"),
    "Margulis": ("Mar-goo-liss", "mar-GOO-lis"),
    "Luca": ("Loo-ka", "LOO-kah"),
    "JADES": ("Jades", "jaydz"),
    "BICEP2": ("Bye-sep two", "BY-sep two"),
    "NANOGrav": ("Nano-grav", "NAN-oh-grav"),
    "DESI": ("Dessy", "DESS-ee"),
    "Euclid": ("Yoo-clid", "YOO-klid"),
    "LIGO": ("Lie-go", "LY-go"),
    "ALMA": ("Alma", "AL-muh"),
    "WMAP": ("double-you map", "DUB-ul-yoo map"),
    "COBE": ("Co-bee", "KOH-bee"),
    "Planck": ("Plunk", "plahnk"),
    "Gaia": ("Guy-uh", "GY-uh"),
    "Hawking": ("Hawking", "HAW-king"),
    "Oceanus Procellarum": ("Oh-shee-ah-nus Pro-sell-ar-um", "oh-shee-AH-nus pro-sel-LAR-um"),
    "Montes Apenninus": ("Mon-tays Appen-eye-nus", "MON-tays ap-en-EYE-nus"),
    "Mare Moscoviense": ("Mah-ray Mosko-vee-en-say", "MAH-ray mos-koh-vee-EN-say"),
    "Mare Imbrium": ("Mah-ray Imbree-um", "MAH-ray IM-bree-um"),
    "Mons Rümker": ("Mons Room-ker", "mons ROOM-ker"),
    "Rupes Recta": ("Roo-pays Rek-tah", "ROO-pays REK-tah"),
    "Reiner Gamma": ("Rye-ner Gamma", "RYE-ner GAM-uh"),
    "Giovanni Battista Riccioli": ("Jo-vahnee Bah-teesta Ree-cho-lee", "jo-VAH-nee bah-TEES-tah ree-CHOH-lee"),
    "Riccioli": ("Ree-cho-lee", "ree-CHOH-lee"),
    "Francesco Maria Grimaldi": ("Fran-chesko Mah-ree-ah Gree-mahl-dee", "fran-CHES-koh mah-REE-ah gree-MAHL-dee"),
    "Theia": ("Thee-uh", "THEE-uh"),
    "Selene": ("Seh-lee-nee", "seh-LEE-nee"),
    "anorthosite": ("an-orth-oh-site", "an-OR-thuh-site"),
    "breccia": ("bretch-ee-uh", "BRETCH-ee-uh"),
    "maria": ("mah-ree-uh", "MAH-ree-uh"),
    "mare": ("mah-ray", "MAH-ray"),
    "mascons": ("mass-cons", "MASS-konz"),
    "Linné": ("Lin-nay", "lin-NAY"),
    "Schröter's": ("Shrer-ter's", "SHRUR-terz"),
    "Kaguya": ("Kah-goo-yah", "kah-GOO-yah"),
    "Chang'e": ("Chahng-uh", "CHAHNG-uh"),
    "Yutu": ("Yoo-too", "YOO-too"),
    "Chandrayaan": ("Chun-dra-yahn", "chun-druh-YAHN"),
    "Pragyan": ("Prag-yahn", "PRAG-yahn"),
    "Von Kármán": ("Von Kar-mahn", "von KAR-mahn"),
    "Aitken": ("Ate-kin", "AYT-kin"),
    "Hertzsprung": ("Herts-sprung", "HERTS-sprung"),
    "Korolev": ("Koro-lyof", "koh-roh-LYOF"),
    "Tsiolkovskiy": ("Tsee-ol-kof-skee", "tsee-ol-KOF-skee"),
    "Mendeleev": ("Men-deh-lay-ef", "men-deh-LAY-ef"),
    "Daedalus": ("Dee-dah-lus", "DEE-duh-lus"),
    "Cabeus": ("Kah-bay-us", "kah-BAY-us"),
    "Malapert": ("Malla-pert", "MAL-uh-pert"),
    "Clavius": ("Clay-vee-us", "CLAY-vee-us"),
    "Lunokhods": ("Loo-no-khods", "loo-noh-KHODZ"),
    "Danuri": ("Dah-noo-ree", "dah-NOO-ree"),
    "SOFIA": ("So-fee-uh", "so-FEE-uh"),
    "LCROSS": ("L Cross", "el-cross"),
    "LADEE": ("Laddie", "LAD-ee"),
    "ShadowCam": ("Shadow Cam", "SHAD-oh cam"),
    "Ina": ("Eena", "EE-nuh"),
    "Aristarchus": ("Arris-tar-kus", "ar-is-TAR-kus"),
    "Tycho": ("Tie-ko", "TY-koh"),
    "Orientale": ("Oh-ree-en-tah-lay", "oh-ree-en-TAH-lay"),
    "Marius": ("Mah-ree-us", "MAH-ree-us"),
    "Descartes": ("Day-cart", "day-KART"),
    "Fra Mauro": ("Frah Mow-roh", "frah MOW-roh"),
    "Taurus-Littrow": ("Taurus Lit-roh", "TOR-us LIT-roh"),
    "Christina Koch": ("Christina Cook", "kris-TEE-nuh cook"),
    "Cernan": ("Sir-nan", "SUR-nan"),
    "Odysseus": ("Oh-diss-ee-us", "oh-DISS-ee-us"),
    "Luna": ("Loona", "LOO-nuh"),
    "Imbrium": ("Imbree-um", "IM-bree-um"),
    "Galileo Galilei": ("Galileo Gali-lay", "gal-ih-LAY-oh gal-ih-LAY"),
    "regolith": ("reg-oh-lith", "REG-oh-lith"),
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
        rows.append(f"| {k} | {guide} | {resp} |")
    rows += ["", "Years and large numbers are written out in words in the script so they are read naturally.",
             "Latin feature names use the common English-language astronomical pronunciation."]
    open(path, "w", encoding="utf-8").write("\n".join(rows) + "\n")
