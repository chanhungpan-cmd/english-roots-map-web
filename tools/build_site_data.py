"""
Build script for English Roots Map Website:
1. Reads c:/Users/hung_/Desktop/English Antigravity/english-roots-trainer/data/roots_data.json (read-only)
   and curated_extra_roots.py.
2. Crops all 172 card illustrations from the 17 posters in
   c:/Users/hung_/Desktop/English Antigravity/English Roots map (read-only)
   and creates web-optimized poster & card JPEGs under images/posters/ and images/cards/.
3. Generates data/roots-map-data.json and data/roots-map-data.js (for offline file:// loading).
4. Runs strict validation checks on all 17 maps, 172 slots, unique roots, IPAs, and Chinese meanings.
"""

import json
import re
import sys
from pathlib import Path
from PIL import Image

TOOLS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TOOLS_DIR.parent
POSTER_SRC_DIR = Path(r"c:\Users\hung_\Desktop\English Antigravity\English Roots map")
ROOTS_JSON_SRC = Path(r"c:\Users\hung_\Desktop\English Antigravity\english-roots-trainer\data\roots_data.json")

POSTER_OUT_DIR = PROJECT_DIR / "images" / "posters"
CARD_OUT_DIR = PROJECT_DIR / "images" / "cards"
DATA_OUT_DIR = PROJECT_DIR / "data"

sys.path.insert(0, str(TOOLS_DIR))
from curated_extra_roots import CURATED_EXTRA_ROOTS

IPA_TOKEN_RE = re.compile(r"/([^/\s]+)/")

# Verified per-template pixel bounding boxes (x0, x1) for cols and (y0, y1) for rows
TEMPLATE_GRIDS = {
    "std_2752_a": {
        "rows": [(236, 852), (884, 1500)],
        "cols": [(44, 552), (584, 1088), (1124, 1628), (1660, 2168), (2200, 2704)],
    },
    "std_2752_b": {
        "rows": [(212, 832), (868, 1488)],
        "cols": [(52, 548), (588, 1080), (1120, 1616), (1652, 2148), (2184, 2680)],
    },
    "std_2720_5x2": {
        "rows": [(296, 868), (896, 1476)],
        "cols": [(56, 548), (580, 1076), (1104, 1600), (1632, 2124), (2156, 2652)],
    },
    "std_2720_4x3": {
        "rows": [(260, 656), (680, 1076), (1100, 1496)],
        "cols": [(56, 680), (712, 1336), (1368, 1992), (2020, 2648)],
    },
    "std_1344_5x2": {
        "rows": [(104, 408), (428, 732)],
        "cols": [(24, 268), (284, 528), (544, 788), (804, 1048), (1064, 1308)],
    },
}

# Exact manifest of all 17 posters (172 illustrated cards)
# Each slot tuple: (poster_label, poster_meaning_en, kind, canonical_id, src_type, src_unit_or_key, src_root_key)
POSTER_MANIFEST = [
    {
        "map_id": "map_01",
        "num": 1,
        "title": "Map 01 · Essential Roots I",
        "subtitle": "10 Essential English Roots (Part 1)",
        "date": "2026-11-07",
        "filename": "20261107 part 1 -Gemini_Generated_Image_mkdhqlmkdhqlmkdh.jpg",
        "template": "std_2752_a",
        "slots": [
            ("SPECT / SPEC", "to look, see", "root", "spect_spec", "pdf", "Unit 1: Essential", "SPECT / SPEC"),
            ("PORT", "to carry", "root", "port", "pdf", "Unit 1: Essential", "PORT"),
            ("DICT", "to say, speak", "root", "dict", "pdf", "Unit 1: Essential", "DICT"),
            ("SCRIB / SCRIPT", "to write", "root", "scrib_script", "pdf", "Unit 1: Essential", "SCRIB / SCRIPT"),
            ("MIT / MISS", "to send, let go", "root", "mit_miss", "pdf", "Unit 1: Essential", "MIT / MISS"),
            ("DUC / DUCT", "to lead, guide", "root", "duc_duct", "pdf", "Unit 1: Essential", "DUC / DUCT"),
            ("TRACT", "to pull, draw", "root", "tract", "pdf", "Unit 1: Essential", "TRACT"),
            ("PRESS", "to press, push", "root", "press", "pdf", "Unit 1: Essential", "PRESS"),
            ("STRUCT", "to build", "root", "struct", "pdf", "Unit 1: Essential", "STRUCT"),
            ("FAC / FACT / FIC", "to make, do", "root", "fac_fact_fic", "pdf", "Unit 1: Essential", "FAC / FACT / FIC"),
        ],
    },
    {
        "map_id": "map_02",
        "num": 2,
        "title": "Map 02 · Essential Roots II",
        "subtitle": "10 Essential English Roots (Part 2)",
        "date": "2026-11-08",
        "filename": "20261108 part 2 Gemini_Generated_Image_8nz14p8nz14p8nz1.jpg",
        "template": "std_2752_a",
        "slots": [
            ("DICT", "to say, speak", "root", "dict", "pdf", "Unit 1: Essential", "DICT"),
            ("PORT", "to carry", "root", "port", "pdf", "Unit 1: Essential", "PORT"),
            ("SPECT", "to look, see", "root", "spect_spec", "pdf", "Unit 1: Essential", "SPECT / SPEC"),
            ("FORM", "shape", "root", "form", "pdf", "Unit 10: Legend", "FORM"),
            ("TRACT", "to pull, draw", "root", "tract", "pdf", "Unit 1: Essential", "TRACT"),
            ("RUPT", "to break", "root", "rupt", "pdf", "Unit 3: Master", "RUPT"),
            ("SCRIB / SCRIPT", "to write", "root", "scrib_script", "pdf", "Unit 1: Essential", "SCRIB / SCRIPT"),
            ("JECT", "to throw", "root", "ject", "pdf", "Unit 2: Advanced", "JECT"),
            ("MIT / MISS", "to send", "root", "mit_miss", "pdf", "Unit 1: Essential", "MIT / MISS"),
            ("CRED", "to believe", "root", "cred", "pdf", "Unit 3: Master", "CRED"),
        ],
    },
    {
        "map_id": "map_03",
        "num": 3,
        "title": "Map 03 · Essential Roots III",
        "subtitle": "10 Essential English Roots (Part 3)",
        "date": "2026-11-08",
        "filename": "20261108 part 3 Gemini_Generated_Image_qopep1qopep1qope.jpg",
        "template": "std_2752_a",
        "slots": [
            ("DUC / DUCT", "to lead", "root", "duc_duct", "pdf", "Unit 1: Essential", "DUC / DUCT"),
            ("FAC / FIC / FECT", "to make, to do", "root", "fac_fact_fic", "pdf", "Unit 1: Essential", "FAC / FACT / FIC"),
            ("FER", "to bear, carry", "root", "fer_lat", "pdf", "Unit 3: Master", "FER / LAT"),
            ("FLECT / FLEX", "to bend", "root", "flect_flex", "pdf", "Unit 7: Pro", "FLECT / FLEX"),
            ("GEN", "birth, origin", "root", "gen", "pdf", "Unit 4: Expert", "GEN"),
            ("MAN", "hand", "root", "man_manu", "pdf", "Unit 6: Elite", "MAN / MANU"),
            ("PEND / PENS", "to hang, weigh", "root", "pend_pens", "pdf", "Unit 3: Master", "PEND / PENS"),
            ("PLIC / PLEX", "to fold, weave", "root", "plic_plex_ply", "pdf", "Unit 3: Master", "PLIC / PLEX / PLY"),
            ("TEN / TAIN", "to hold", "root", "tain_ten", "pdf", "Unit 2: Advanced", "TAIN / TEN"),
            ("VID / VIS", "to see", "root", "vid_vis", "pdf", "Unit 2: Advanced", "VID / VIS"),
        ],
    },
    {
        "map_id": "map_04",
        "num": 4,
        "title": "Map 04 · Essential Prefixes I",
        "subtitle": "10 Essential English Prefixes",
        "date": "2026-11-08",
        "filename": "20261108 preflix Gemini_Generated_Image_9m0wuq9m0wuq9m0w.jpg",
        "template": "std_2752_a",
        "slots": [
            ("PER", "through, completely", "prefix", "prefix_per", "curated", "PER", "PER"),
            ("PRO", "forward, for", "prefix", "prefix_pro", "curated", "PRO", "PRO"),
            ("SU / SUB", "under, below", "prefix", "prefix_sub", "curated", "SU / SUB", "SU / SUB"),
            ("RETRO", "backward, back", "prefix", "prefix_retro", "curated", "RETRO", "RETRO"),
            ("INTRO", "inward, into", "prefix", "prefix_intro", "curated", "INTRO", "INTRO"),
            ("TRANS", "across, beyond", "prefix", "prefix_trans", "curated", "TRANS", "TRANS"),
            ("EX", "out, out of", "prefix", "prefix_ex", "curated", "EX", "EX"),
            ("IM / IN", "in, into", "prefix", "prefix_im_in", "curated", "IM / IN", "IM / IN"),
            ("CON", "with, together", "prefix", "prefix_con", "curated", "CON", "CON"),
            ("RE", "again, back", "prefix", "prefix_re", "curated", "RE", "RE"),
        ],
    },
    {
        "map_id": "map_05",
        "num": 5,
        "title": "Map 05 · Prefixes & Roots II",
        "subtitle": "10 Essential English Prefixes & Roots",
        "date": "2026-11-09",
        "filename": "20261109 preflix Gemini_Generated_Image_46x50646x50646x5.jpeg",
        "template": "std_2752_a",
        "slots": [
            ("DE", "down, away, from", "prefix", "prefix_de", "curated", "DE", "DE"),
            ("PRE", "before, in front of", "prefix", "prefix_pre", "curated", "PRE", "PRE"),
            ("CONTRA", "against, opposite", "prefix", "prefix_contra", "curated", "CONTRA", "CONTRA"),
            ("VER", "true, truth", "root", "ver", "pdf", "Unit 14: Imperial", "VER"),
            ("IN", "not, inside", "prefix", "prefix_in_not", "curated", "IN", "IN"),
            ("VALE", "farewell, strong", "root", "vale", "curated", "VALE", "VALE"),
            ("AD", "to, toward", "prefix", "prefix_ad", "curated", "AD", "AD"),
            ("DIS", "apart, away, not", "prefix", "prefix_dis", "curated", "DIS", "DIS"),
            ("VIA", "way, road", "root", "via", "curated", "VIA", "VIA"),
            ("ABS", "away, from", "prefix", "prefix_abs", "curated", "ABS", "ABS"),
        ],
    },
    {
        "map_id": "map_06",
        "num": 6,
        "title": "Map 06 · Master Roots",
        "subtitle": "10 Master-Level English Roots",
        "date": "2026-11-10",
        "filename": "20261110 Gemini_Generated_Image_r3m5oyr3m5oyr3m5.jpeg",
        "template": "std_2752_a",
        "slots": [
            ("FER / LAT", "to bear, carry", "root", "fer_lat", "pdf", "Unit 3: Master", "FER / LAT"),
            ("GRAD / GRESS", "to step, go", "root", "grad_gress", "pdf", "Unit 3: Master", "GRAD / GRESS"),
            ("VERT / VERS", "to turn", "root", "vert_vers", "pdf", "Unit 3: Master", "VERT / VERS"),
            ("PEND / PENS", "to hang, weigh", "root", "pend_pens", "pdf", "Unit 3: Master", "PEND / PENS"),
            ("VEN / VENT", "to come", "root", "ven_vent", "pdf", "Unit 3: Master", "VEN / VENT"),
            ("PLIC / PLEX / PLY", "to fold, weave", "root", "plic_plex_ply", "pdf", "Unit 3: Master", "PLIC / PLEX / PLY"),
            ("CLUD / CLUS", "to close, shut", "root", "clud_clus", "pdf", "Unit 3: Master", "CLUD / CLUS"),
            ("CRED", "to believe", "root", "cred", "pdf", "Unit 3: Master", "CRED"),
            ("RUPT", "to break", "root", "rupt", "pdf", "Unit 3: Master", "RUPT"),
            ("TANG / TACT", "to touch", "root", "tang_tact", "pdf", "Unit 3: Master", "TANG / TACT"),
        ],
    },
    {
        "map_id": "map_07",
        "num": 7,
        "title": "Map 07 · Expert Roots",
        "subtitle": "10 Expert-Level English Roots",
        "date": "2026-11-11",
        "filename": "20261111- Gemini_Generated_Image_vlebo3vlebo3vleb.jpeg",
        "template": "std_2752_a",
        "slots": [
            ("ANIM", "life", "root", "anim", "pdf", "Unit 4: Expert", "ANIM"),
            ("FIN", "end", "root", "fin", "pdf", "Unit 4: Expert", "FIN"),
            ("FLU", "flow", "root", "flu_flux", "pdf", "Unit 4: Expert", "FLU / FLUX"),
            ("GEN", "birth", "root", "gen", "pdf", "Unit 4: Expert", "GEN"),
            ("JUR", "law", "root", "jud_jur_jus", "pdf", "Unit 4: Expert", "JUD / JUR / JUS"),
            ("LUM", "light", "root", "lum_luc", "pdf", "Unit 4: Expert", "LUM / LUC"),
            ("MUT", "change", "root", "mut", "pdf", "Unit 4: Expert", "MUT"),
            ("NOV", "new", "root", "nov", "pdf", "Unit 4: Expert", "NOV"),
            ("PATH", "feeling", "root", "path_pass", "pdf", "Unit 4: Expert", "PATH / PASS"),
            ("CORD", "heart", "root", "cord_cor", "pdf", "Unit 4: Expert", "CORD / COR"),
        ],
    },
    {
        "map_id": "map_08",
        "num": 8,
        "title": "Map 08 · Ultimate Roots",
        "subtitle": "10 Ultimate-Level English Roots",
        "date": "2026-11-13",
        "filename": "20261113 Gemini_Generated_Image_l1q2mql1q2mql1q2.jpeg",
        "template": "std_2752_a",
        "slots": [
            ("CAPIT", "head", "root", "capit_cipit", "pdf", "Unit 5: Ultimate", "CAPIT / CIPIT"),
            ("CORP", "body", "root", "corp_corpor", "pdf", "Unit 5: Ultimate", "CORP / CORPOR"),
            ("CUR", "run", "root", "cur_curs", "pdf", "Unit 5: Ultimate", "CUR / CURS"),
            ("GREG", "flock", "root", "greg", "pdf", "Unit 5: Ultimate", "GREG"),
            ("OMNI", "all", "root", "omni", "pdf", "Unit 5: Ultimate", "OMNI"),
            ("POT", "power", "root", "pot_poss", "pdf", "Unit 5: Ultimate", "POT / POSS"),
            ("SENS", "feel", "root", "sens_sent", "pdf", "Unit 5: Ultimate", "SENS / SENT"),
            ("TEMPOR", "time", "root", "tempor", "pdf", "Unit 5: Ultimate", "TEMPOR"),
            ("TEND", "stretch", "root", "tend_tens", "pdf", "Unit 5: Ultimate", "TEND / TENS"),
            ("VIV", "life", "root", "viv_vit", "pdf", "Unit 5: Ultimate", "VIV / VIT"),
        ],
    },
    {
        "map_id": "map_09",
        "num": 9,
        "title": "Map 09 · Elite Roots",
        "subtitle": "10 Elite-Level English Roots",
        "date": "2026-11-15",
        "filename": "20261115 Gemini_Generated_Image_v4ftmrv4ftmrv4ft.jpg",
        "template": "std_2752_a",
        "slots": [
            ("BEN / BENE", "good, well", "root", "ben_bene", "pdf", "Unit 6: Elite", "BEN / BENE"),
            ("MAL", "bad, evil", "root", "mal", "pdf", "Unit 6: Elite", "MAL"),
            ("MAN / MANU", "hand", "root", "man_manu", "pdf", "Unit 6: Elite", "MAN / MANU"),
            ("PED / POD", "foot", "root", "ped_pod", "pdf", "Unit 6: Elite", "PED / POD"),
            ("GRAPH / GRAM", "to write, draw", "root", "graph_gram", "pdf", "Unit 6: Elite", "GRAPH / GRAM"),
            ("PHON", "sound, voice", "root", "phon", "pdf", "Unit 6: Elite", "PHON"),
            ("MORPH", "shape, form", "root", "morph", "pdf", "Unit 6: Elite", "MORPH"),
            ("FID", "trust, faith", "root", "fid", "pdf", "Unit 6: Elite", "FID"),
            ("TORT / TORS", "to twist", "root", "tort_tors", "pdf", "Unit 6: Elite", "TORT / TORS"),
            ("VOR", "to eat, devour", "root", "vor", "pdf", "Unit 6: Elite", "VOR"),
        ],
    },
    {
        "map_id": "map_10",
        "num": 10,
        "title": "Map 10 · Pro Roots",
        "subtitle": "10 Pro-Level English Roots",
        "date": "2026-11-17",
        "filename": "20261117 Gemini_Generated_Image_6e45ni6e45ni6e45.jpeg",
        "template": "std_2752_a",
        "slots": [
            ("CLIN", "lean", "root", "clin", "pdf", "Unit 7: Pro", "CLIN"),
            ("COG / COGN", "know", "root", "cog_cogn", "pdf", "Unit 7: Pro", "COG / COGN"),
            ("CRAT / CRACY", "rule", "root", "crat_cracy", "pdf", "Unit 7: Pro", "CRAT / CRACY"),
            ("DEM / DEMO", "people", "root", "dem_demo", "pdf", "Unit 7: Pro", "DEM / DEMO"),
            ("ERR", "wander", "root", "err", "pdf", "Unit 7: Pro", "ERR"),
            ("FLECT / FLEX", "bend", "root", "flect_flex", "pdf", "Unit 7: Pro", "FLECT / FLEX"),
            ("FRAG / FRACT", "break", "root", "frag_fract", "pdf", "Unit 7: Pro", "FRAG / FRACT"),
            ("LITER", "letter", "root", "liter", "pdf", "Unit 7: Pro", "LITER"),
            ("NOM / NYM", "name", "root", "nom_nym", "pdf", "Unit 7: Pro", "NOM / NYM"),
            ("PON / POS", "place", "root", "pon_pos", "pdf", "Unit 7: Pro", "PON / POS"),
        ],
    },
    {
        "map_id": "map_11",
        "num": 11,
        "title": "Map 11 · Scholar Roots",
        "subtitle": "10 Scholar-Level English Roots",
        "date": "2026-11-18",
        "filename": "20261118 -Gemini_Generated_Image_4na2wk4na2wk4na2.jpeg",
        "template": "std_2752_a",
        "slots": [
            ("ARCH", "chief, rule", "root", "arch", "pdf", "Unit 8: Scholar", "ARCH"),
            ("CIDE / CISE", "cut", "root", "cide_cise", "pdf", "Unit 8: Scholar", "CIDE / CISE"),
            ("FORT", "strong", "root", "fort", "pdf", "Unit 8: Scholar", "FORT"),
            ("LOC", "place", "root", "loc_loco", "pdf", "Unit 8: Scholar", "LOC / LOCO"),
            ("MAGN", "large, great", "root", "magn_magni", "pdf", "Unit 8: Scholar", "MAGN / MAGNI"),
            ("MATER / MATR", "mother", "root", "mater_matr", "pdf", "Unit 8: Scholar", "MATER / MATR"),
            ("PHIL", "love", "root", "phil_philo", "pdf", "Unit 8: Scholar", "PHIL / PHILO"),
            ("SECT", "divide, cut", "root", "sect_sec", "pdf", "Unit 8: Scholar", "SECT / SEC"),
            ("TERM", "end", "root", "term_termin", "pdf", "Unit 8: Scholar", "TERM / TERMIN"),
            ("VOL", "will, wish", "root", "vol_voli", "pdf", "Unit 8: Scholar", "VOL / VOLI"),
        ],
    },
    {
        "map_id": "map_12",
        "num": 12,
        "title": "Map 12 · Grandmaster Roots",
        "subtitle": "10 Grandmaster-Level English Roots",
        "date": "2026-11-19",
        "filename": "20261119 Gemini_Generated_Image_qqh2a3qqh2a3qqh2.jpeg",
        "template": "std_2752_b",
        "slots": [
            ("AQUA / HYDR", "water", "root", "aqua_hydr", "pdf", "Unit 9: Grandmaster", "AQUA / HYDR"),
            ("BIO", "life", "root", "bio", "pdf", "Unit 9: Grandmaster", "BIO"),
            ("GEO", "earth", "root", "geo", "pdf", "Unit 9: Grandmaster", "GEO"),
            ("METER / METR", "measure", "root", "meter_metr", "pdf", "Unit 9: Grandmaster", "METER / METR"),
            ("MOB / MOT / MOV", "move", "root", "mob_mot_mov", "pdf", "Unit 9: Grandmaster", "MOB / MOT / MOV"),
            ("NAT", "birth, nature", "root", "nat", "pdf", "Unit 9: Grandmaster", "NAT"),
            ("PATER / PATR", "father", "root", "pater_patr", "pdf", "Unit 9: Grandmaster", "PATER / PATR"),
            ("PSYCH", "mind, soul", "root", "psych", "pdf", "Unit 9: Grandmaster", "PSYCH"),
            ("SOL / SOLI", "alone", "root", "sol_soli", "pdf", "Unit 9: Grandmaster", "SOL / SOLI"),
            ("THERM", "heat", "root", "therm", "pdf", "Unit 9: Grandmaster", "THERM"),
        ],
    },
    {
        "map_id": "map_13",
        "num": 13,
        "title": "Map 13 · Legend Roots",
        "subtitle": "10 Legend-Level English Roots",
        "date": "2026-11-24",
        "filename": "20261124 Gemini_Generated_Image_upu3tnupu3tnupu3.jpeg",
        "template": "std_2752_b",
        "slots": [
            ("ASTR / STELL", "star", "root", "astr_stell", "pdf", "Unit 10: Legend", "ASTR / STELL"),
            ("AUTO", "self", "root", "auto", "pdf", "Unit 10: Legend", "AUTO"),
            ("CLAR", "clear", "root", "clar", "pdf", "Unit 10: Legend", "CLAR"),
            ("CYCL", "circle, wheel", "root", "cycl", "pdf", "Unit 10: Legend", "CYCL"),
            ("FORM", "shape", "root", "form", "pdf", "Unit 10: Legend", "FORM"),
            ("MEDI", "middle", "root", "medi", "pdf", "Unit 10: Legend", "MEDI"),
            ("MICRO / MACRO", "small, large", "root", "micro_macro", "pdf", "Unit 10: Legend", "MICRO / MACRO"),
            ("PHOB", "fear", "root", "phob", "pdf", "Unit 10: Legend", "PHOB"),
            ("SCOP", "look, view", "root", "scop", "pdf", "Unit 10: Legend", "SCOP"),
            ("SIGN", "mark, sign", "root", "sign", "pdf", "Unit 10: Legend", "SIGN"),
        ],
    },
    {
        "map_id": "map_14",
        "num": 14,
        "title": "Map 14 · Mythic Roots",
        "subtitle": "10 Mythic-Level English Roots",
        "date": "2026-11-25",
        "filename": "20261125 Gemini_Generated_Image_w3e8i9w3e8i9w3e8.jpeg",
        "template": "std_2752_b",
        "slots": [
            ("ACT / AG", "do, drive", "root", "act_ag", "pdf", "Unit 11: Mythic", "ACT / AG"),
            ("ANN / ENN", "year", "root", "ann_enn", "pdf", "Unit 11: Mythic", "ANN / ENN"),
            ("CIV / CIT", "citizen, city", "root", "civ_cit", "pdf", "Unit 11: Mythic", "CIV / CIT"),
            ("DOM / DOMIN", "house, rule", "root", "dom_domin", "pdf", "Unit 11: Mythic", "DOM / DOMIN"),
            ("EQU / EQUI", "equal", "root", "equ_equi", "pdf", "Unit 11: Mythic", "EQU / EQUI"),
            ("GRAT / GRAC", "thankful, pleasing", "root", "grat_grac", "pdf", "Unit 11: Mythic", "GRAT / GRAC"),
            ("LAB / LABOR", "work", "root", "lab_labor", "pdf", "Unit 11: Mythic", "LAB / LABOR"),
            ("LECT / LEG", "choose, read", "root", "lect_leg", "pdf", "Unit 11: Mythic", "LECT / LEG"),
            ("MEM", "remember, mind", "root", "mem", "pdf", "Unit 11: Mythic", "MEM"),
            ("RECT / REG", "straight, rule", "root", "rect_reg", "pdf", "Unit 11: Mythic", "RECT / REG"),
        ],
    },
    {
        "map_id": "map_15",
        "num": 15,
        "title": "Map 15 · Titan Roots",
        "subtitle": "10 Titan-Level English Roots",
        "date": "2026-11-30",
        "filename": "20261130 Gemini_Generated_Image_3rvhcc3rvhcc3rvh.jpeg",
        "template": "std_2720_5x2",
        "slots": [
            ("ALT", "high, deep", "root", "alt", "pdf", "Unit 12: Titan", "ALT"),
            ("BREV", "short, brief", "root", "brev", "pdf", "Unit 12: Titan", "BREV"),
            ("CAD / CAS / CID", "fall, happen", "root", "cad_cas_cid", "pdf", "Unit 12: Titan", "CAD / CAS / CID"),
            ("CENT", "hundred", "root", "cent", "pdf", "Unit 12: Titan", "CENT"),
            ("CLAM / CLAIM", "cry out, shout", "root", "clam_claim", "pdf", "Unit 12: Titan", "CLAM / CLAIM"),
            ("FIG", "shape, form", "root", "fig", "pdf", "Unit 12: Titan", "FIG"),
            ("HER / HES", "stick, cling", "root", "her_hes", "pdf", "Unit 12: Titan", "HER / HES"),
            ("JUNCT / JOIN", "join, connect", "root", "junct_join", "pdf", "Unit 12: Titan", "JUNCT / JOIN"),
            ("LIBER", "free", "root", "liber", "pdf", "Unit 12: Titan", "LIBER"),
            ("SERV", "serve, keep", "root", "serv", "pdf", "Unit 12: Titan", "SERV"),
        ],
    },
    {
        "map_id": "map_16",
        "num": 16,
        "title": "Map 16 · Sovereign Roots",
        "subtitle": "12 Sovereign-Level English Roots",
        "date": "2026-12-08",
        "filename": "20261208 Gemini_Generated_Image_oe3g16oe3g16oe3g.jpeg",
        "template": "std_2720_4x3",
        "slots": [
            ("CERT", "sure, decide", "root", "cert", "pdf", "Unit 13: Sovereign", "CERT"),
            ("CUR / CURE", "care", "root", "cur_cure", "pdf", "Unit 13: Sovereign", "CUR / CURE"),
            ("DUR", "hard, last", "root", "dur", "pdf", "Unit 13: Sovereign", "DUR"),
            ("FIRM", "strong, steady", "root", "firm", "pdf", "Unit 13: Sovereign", "FIRM"),
            ("GRAV", "heavy, serious", "root", "grav", "pdf", "Unit 13: Sovereign", "GRAV"),
            ("MOD", "measure, manner", "root", "mod", "pdf", "Unit 13: Sovereign", "MOD"),
            ("NOT / GNOS", "know, mark", "root", "not_gnos", "pdf", "Unit 13: Sovereign", "NOT / GNOS"),
            ("ORD / ORDIN", "order, rank", "root", "ord_ordin", "pdf", "Unit 13: Sovereign", "ORD / ORDIN"),
            ("PART / PARC", "part, share", "root", "part_parc", "curated", "PART / PARC", "PART / PARC"),
            ("RAD / RADI", "ray, spoke", "root", "rad_radi", "pdf", "Unit 14: Imperial", "RAD / RADI"),
            ("SOLV / SOLUT", "loosen, free", "root", "solv_solut", "pdf", "Unit 13: Sovereign", "SOLV / SOLUT"),
            ("VAL / VAIL", "strong, worth", "root", "val_vail", "pdf", "Unit 13: Sovereign", "VAL / VAIL"),
        ],
    },
    {
        "map_id": "map_17",
        "num": 17,
        "title": "Map 17 · Imperial Roots",
        "subtitle": "10 Imperial-Level English Roots",
        "date": "2026-12-11",
        "filename": "20261211 Gemini_Generated_Image_lqjxrylqjxrylqjx.jpeg",
        "template": "std_1344_5x2",
        "slots": [
            ("ALTER / ALI", "other, change", "root", "alter_ali", "pdf", "Unit 14: Imperial", "ALTER / ALI"),
            ("ART", "skill, craft", "root", "art", "pdf", "Unit 14: Imperial", "ART"),
            ("BELL", "war", "root", "bell", "pdf", "Unit 14: Imperial", "BELL"),
            ("CAP / CIP", "take, seize", "root", "cap_cip", "curated", "CAP / CIP", "CAP / CIP"),
            ("DIGN", "worthy, honor", "root", "dign", "pdf", "Unit 14: Imperial", "DIGN"),
            ("FACIL / FACULT", "easy, ability", "root", "facil_facult", "pdf", "Unit 14: Imperial", "FACIL / FACULT"),
            ("FRANG / FRING", "break", "root", "frang_fring", "curated", "FRANG / FRING", "FRANG / FRING"),
            ("HAB / HIBIT", "have, hold, live", "root", "hab_hibit", "pdf", "Unit 14: Imperial", "HAB / HIBIT"),
            ("MON / MONIT", "warn, advise", "root", "mon_monit", "pdf", "Unit 14: Imperial", "MON / MONIT"),
            ("PROB / PROV", "test, prove", "root", "prob_prov", "pdf", "Unit 14: Imperial", "PROB / PROV"),
        ],
    },
]


def clean_root_and_ipa(raw_root: str, raw_ipa: str) -> tuple[str, str]:
    """Extract clean root label and deduplicated /IPA/ tokens."""
    combined = f"{raw_root} {raw_ipa}"
    ipas = []
    for m in IPA_TOKEN_RE.finditer(combined):
        tok = m.group(1)
        if not tok.isupper():
            formatted = f"/{tok}/"
            if formatted not in ipas:
                ipas.append(formatted)

    def strip_ipa(m):
        return "" if not m.group(1).isupper() else m.group(0)

    name = IPA_TOKEN_RE.sub(strip_ipa, raw_root).replace("·", " ")
    name = re.sub(r"\s+", " ", name).strip(" /")
    return name, " · ".join(ipas)


TRUNCATED_ZH_FIXES = {
    "law, swear, right": "法律、發誓、公正",
    "house, master, rule": "家、主人、統治",
    "thankful, pleasing, favor": "感謝、愉悅、恩惠",
    "loosen, release, untie": "鬆開、釋放、解開",
    "easy, capable, skill": "容易、能力、技巧",
    "warn, advise, remind": "警告、勸告、提醒",
}


def split_meaning(raw_meaning: str) -> tuple[str, str]:
    """Split 'to look, see（看、觀察）' into (meaning_en, meaning_zh), fixing truncated PDF headings."""
    text = raw_meaning.strip()
    m = re.match(r"^(.*?)\s*[（(]([^）)]+)[）)]?\s*$", text)
    if m:
        en = m.group(1).strip()
        zh = m.group(2).strip()
        if en in TRUNCATED_ZH_FIXES and not text.endswith(("）", ")")):
            zh = TRUNCATED_ZH_FIXES[en]
        return en, zh
    return text, ""


ZH_SPLIT_OVERRIDES = {
    "conspicuous": "目的",
    "subject": "的)",
    "civil": "的、有禮的",
    "casual": "的、偶然的",
    "liberal": "的、慷慨的",
    "firm": "的、公司",
    "grave": "的、墳墓",
    "moderate": "的、主持",
    "radical": "的、激進分子",
    "alternate": "的、候補者",
    "alien": "的、外星生物",
}


def fix_zh_split(word: str, meaning_zh: str, sentence_zh: str) -> tuple[str, str]:
    """Repair PDF mid-word splits where trailing meaning characters landed at start of sentence_zh."""
    m_zh = meaning_zh.strip()
    s_zh = sentence_zh.strip()
    override = ZH_SPLIT_OVERRIDES.get(word.strip().lower())
    if override and s_zh.startswith(override):
        return m_zh + override, s_zh[len(override):].strip()
    if s_zh.startswith("的"):
        return m_zh + "的", s_zh[1:].strip()
    return m_zh, s_zh


def load_pdf_lookup() -> dict[tuple[str, str], dict]:
    """Load Units 1-14 from roots_data.json keyed by (unit_name, cleaned_root_name)."""
    raw = json.loads(ROOTS_JSON_SRC.read_text(encoding="utf-8"))
    lookup = {}
    for u in raw["units"]:
        unit_name = u["unit"]
        if not unit_name.startswith("Unit"):
            continue
        for r in u["roots"]:
            clean_name, clean_ipa = clean_root_and_ipa(r["root"], r.get("ipa", ""))
            meaning_en, meaning_zh = split_meaning(r["meaning"])
            words = []
            for w in r["words"]:
                fixed_meaning_zh, fixed_sentence_zh = fix_zh_split(
                    w["word"], w["meaning_zh"], w["sentence_zh"]
                )
                words.append({
                    "word": w["word"].strip(),
                    "ipa": w["ipa"].strip(),
                    "meaning_zh": fixed_meaning_zh,
                    "sentence_en": w["sentence_en"].strip(),
                    "sentence_zh": fixed_sentence_zh,
                })
            lookup[(unit_name, clean_name)] = {
                "root": clean_name,
                "kind": "root",
                "ipa": clean_ipa,
                "meaning_en": meaning_en,
                "meaning_zh": meaning_zh,
                "unit": unit_name,
                "words": words,
            }
    return lookup


def main():
    POSTER_OUT_DIR.mkdir(parents=True, exist_ok=True)
    CARD_OUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_OUT_DIR.mkdir(parents=True, exist_ok=True)

    pdf_lookup = load_pdf_lookup()

    maps_out = []
    canonical_roots: dict[str, dict] = {}

    for m_def in POSTER_MANIFEST:
        src_path = POSTER_SRC_DIR / m_def["filename"]
        if not src_path.exists():
            raise FileNotFoundError(f"Missing source poster: {src_path}")

        grid = TEMPLATE_GRIDS[m_def["template"]]
        rows = grid["rows"]
        cols = grid["cols"]
        expected_slots = len(rows) * len(cols)
        assert len(m_def["slots"]) == expected_slots, (
            f"{m_def['map_id']} expected {expected_slots} slots, got {len(m_def['slots'])}"
        )

        # Open poster and save web-optimized copy
        with Image.open(src_path) as im:
            im_rgb = im.convert("RGB")
            orig_w, orig_h = im_rgb.size

            poster_rel = f"images/posters/{m_def['map_id']}.jpg"
            poster_out = PROJECT_DIR / poster_rel
            if orig_w > 1600:
                new_h = round(orig_h * (1600 / orig_w))
                poster_img = im_rgb.resize((1600, new_h), Image.LANCZOS)
            else:
                poster_img = im_rgb
            poster_img.save(poster_out, "JPEG", quality=86, optimize=True, progressive=True)

            pad = 6 if orig_w >= 2000 else 3
            slots_out = []

            for idx, slot_def in enumerate(m_def["slots"]):
                (
                    poster_label,
                    poster_meaning_en,
                    kind,
                    canonical_id,
                    src_type,
                    src_unit_or_key,
                    src_root_key,
                ) = slot_def

                r_i = idx // len(cols)
                c_i = idx % len(cols)
                y0, y1 = rows[r_i]
                x0, x1 = cols[c_i]

                cx0 = max(0, x0 - pad)
                cy0 = max(0, y0 - pad)
                cx1 = min(orig_w, x1 + pad)
                cy1 = min(orig_h, y1 + pad)

                card_rel = f"images/cards/{m_def['map_id']}_{idx+1:02d}.jpg"
                card_out = PROJECT_DIR / card_rel
                card_crop = im_rgb.crop((cx0, cy0, cx1, cy1))
                cw, ch = card_crop.size
                if cw > 480:
                    card_crop = card_crop.resize((480, round(ch * (480 / cw))), Image.LANCZOS)
                card_crop.save(card_out, "JPEG", quality=86, optimize=True)

                # Percentage bounding box relative to full poster image
                bbox = [
                    round((cx0 / orig_w) * 100, 2),
                    round((cy0 / orig_h) * 100, 2),
                    round(((cx1 - cx0) / orig_w) * 100, 2),
                    round(((cy1 - cy0) / orig_h) * 100, 2),
                ]

                if src_type == "pdf":
                    entry = pdf_lookup.get((src_unit_or_key, src_root_key))
                    if not entry:
                        raise KeyError(f"Missing PDF entry: {(src_unit_or_key, src_root_key)}")
                else:
                    entry = CURATED_EXTRA_ROOTS.get(src_root_key)
                    if not entry:
                        raise KeyError(f"Missing curated entry: {src_root_key}")

                # Register or enrich canonical root
                if canonical_id not in canonical_roots:
                    canonical_roots[canonical_id] = {
                        "id": canonical_id,
                        "root": entry["root"],
                        "poster_labels": [poster_label],
                        "kind": kind,
                        "ipa": entry["ipa"],
                        "meaning_en": entry["meaning_en"],
                        "meaning_zh": entry["meaning_zh"],
                        "source_unit": entry.get("unit", "Curated Prefix & Root Set"),
                        "primary_image": card_rel,
                        "artworks": [
                            {
                                "map_id": m_def["map_id"],
                                "map_title": m_def["title"],
                                "slot_num": idx + 1,
                                "label": poster_label,
                                "image": card_rel,
                            }
                        ],
                        "map_refs": [
                            {
                                "map_id": m_def["map_id"],
                                "map_title": m_def["title"],
                                "slot_num": idx + 1,
                            }
                        ],
                        "words": entry["words"],
                    }
                else:
                    cr = canonical_roots[canonical_id]
                    if poster_label not in cr["poster_labels"]:
                        cr["poster_labels"].append(poster_label)
                    cr["artworks"].append({
                        "map_id": m_def["map_id"],
                        "map_title": m_def["title"],
                        "slot_num": idx + 1,
                        "label": poster_label,
                        "image": card_rel,
                    })
                    cr["map_refs"].append({
                        "map_id": m_def["map_id"],
                        "map_title": m_def["title"],
                        "slot_num": idx + 1,
                    })

                slots_out.append({
                    "slot_num": idx + 1,
                    "poster_label": poster_label,
                    "poster_meaning_en": poster_meaning_en,
                    "kind": kind,
                    "root_id": canonical_id,
                    "card_image": card_rel,
                    "bbox": bbox,
                })

        maps_out.append({
            "map_id": m_def["map_id"],
            "num": m_def["num"],
            "title": m_def["title"],
            "subtitle": m_def["subtitle"],
            "date": m_def["date"],
            "poster_image": poster_rel,
            "cols": len(cols),
            "rows": len(rows),
            "slots": slots_out,
        })

    roots_list = list(canonical_roots.values())
    total_examples = sum(len(r["words"]) for r in roots_list)
    total_slots = sum(len(m["slots"]) for m in maps_out)

    # Strict validation assertions
    assert len(maps_out) == 17, f"Expected 17 maps, got {len(maps_out)}"
    assert total_slots == 172, f"Expected 172 total slots, got {total_slots}"

    for m in maps_out:
        assert (PROJECT_DIR / m["poster_image"]).exists(), f"Missing poster {m['poster_image']}"
        for s in m["slots"]:
            assert (PROJECT_DIR / s["card_image"]).exists(), f"Missing card {s['card_image']}"

    for r in roots_list:
        assert r["root"] and not IPA_TOKEN_RE.search(r["root"]), f"Dirty root name: {r['root']}"
        assert r["ipa"].startswith("/") and r["ipa"].endswith("/"), f"Bad root IPA for {r['root']}: {r['ipa']}"
        assert r["meaning_en"], f"Missing meaning_en for {r['root']}"
        assert r["meaning_zh"], f"Missing meaning_zh for {r['root']}"
        assert len(r["words"]) >= 6, f"Too few words for {r['root']}: {len(r['words'])}"
        for w in r["words"]:
            assert w["word"], f"Missing word in {r['root']}"
            assert w["ipa"].startswith("/"), f"Missing/bad word IPA for {w['word']}: {w['ipa']}"
            assert w["meaning_zh"], f"Missing word meaning_zh for {w['word']}"
            assert w["sentence_en"], f"Missing sentence_en for {w['word']}"
            assert w["sentence_zh"], f"Missing sentence_zh for {w['word']}"

    payload = {
        "stats": {
            "total_maps": len(maps_out),
            "total_slots": total_slots,
            "total_unique_roots": len(roots_list),
            "total_roots_only": sum(1 for r in roots_list if r["kind"] == "root"),
            "total_prefixes_only": sum(1 for r in roots_list if r["kind"] == "prefix"),
            "total_examples": total_examples,
        },
        "maps": maps_out,
        "roots": roots_list,
    }

    json_path = DATA_OUT_DIR / "roots-map-data.json"
    js_path = DATA_OUT_DIR / "roots-map-data.js"
    json_text = json.dumps(payload, ensure_ascii=False, indent=2)
    json_path.write_text(json_text, encoding="utf-8")
    js_path.write_text(f"window.ROOTS_MAP_DATA = {json_text};\n", encoding="utf-8")

    print("Build & validation PASSED!")
    print("Stats:", json.dumps(payload["stats"], indent=2))


if __name__ == "__main__":
    main()
