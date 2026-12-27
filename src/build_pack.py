#!/usr/bin/env python3
"""Build JP+ Missing Pack Vol.1: sprites + NML + lang, then compile outside."""
import os, sys
sys.path.insert(0, ".")
from gen_pack import car_sheet, loco_sheet, purchase

os.makedirs("gfx", exist_ok=True); os.makedirs("lang", exist_ok=True)
STEEL = (172, 176, 182); WHITE = (238, 240, 242)
# id, ja, en, intro, speed, doors, style, body, c1, c2, extra, motor_kW, cap( cab,mid,trailer ), diesel
S = [
 ("e501","E501系","E501 Series","1995-12-01",120,4,"commuter",(126,130,136),(0,150,105),(168,205,60),{"face_style":"e501face","door_pos":[1,9,17,25],"upper_band":True,"band_top":(246,246,246),"band_y":10,"body_lo":(94,98,104),"c2":(0,150,105)},480,(140,150,130),0),
 ("e129","E129系","E129 Series","2014-12-06",110,3,"commuter",STEEL,(250,196,0),(244,150,160),{"face_style":"commuter","frame":(246,246,246),"door_pos":[2,13,24],"upper_band":True,"band2":True,"band_y":10,"win_color":(96,118,124),"dots":[(250,196,0),(244,150,160),(244,150,160)]},600,(128,136,118),0),
 ("e259","E259系","E259 Series","2009-10-01",130,2,"express",WHITE,(198,30,44),(40,40,46),{"face_style":"mask","face":(18,18,22),"mask_top":(246,246,246),"door_pos":[1,28],"winband":True,"band_y":11},560,(58,64,52),0),
 ("e261","E261系","E261 Series","2020-03-14",120,2,"express",(34,64,114),(24,48,104),(24,48,104),{"face_style":"saphirface","face":(24,48,104),"door_pos":[1,28],"winband":True,"win_color":(8,14,22),"band_y":None,"body_hi":(74,112,162),"roof":(24,48,104)},600,(44,50,40),0),
 ("e653","E653系","E653 Series","1997-10-01",130,3,"express",(198,202,206),(238,110,20),(238,110,20),{"face_style":"slope","face":(246,246,246),"shield_tall":True,"door_pos":[2,14,26],"band_y":10,"band2":True,"band3":True},560,(92,100,84),0),
 ("e657","E657系","E657 Series","2012-03-17",130,2,"express",WHITE,(219,66,38),(219,66,38),{"face_style":"slope","face":(246,246,246),"shield_tall":True,"door_pos":[1,28],"winband":True,"band_y":12},600,(62,68,56),0),
 ("e737","737系","737 Series","2023-05-30",120,3,"commuter",(243,230,234),(104,188,228),(168,198,72),{"face_style":"commuter","frame":(16,16,18),"door_pos":[2,13,24],"band_y":None,"dots":[(250,196,0),(120,190,60),(120,190,60)]},560,(130,138,120),0),
 ("e273","273系","273 Series","2024-04-06",120,2,"express",(178,126,74),(96,64,34),(96,64,34),{"face_style":"stripe","face":(178,126,74),"door_pos":[1,28],"winpanel":(240,235,224),"win_color":(28,48,78),"band_y":None,"gangway":False,"roof":(178,126,74)},600,(62,68,56),0),
 ("e883","883系","883 Series","1995-03-18",130,2,"express",(196,202,208),(0,128,158),(0,128,158),{"face_style":"slope","face":(0,128,158),"door_pos":[1,28],"band_y":None,"nose_side":(0,128,158),"door_color":(0,128,158)},480,(60,66,54),0),
 ("e885","885系","885 Series","1999-06-11",130,2,"express",WHITE,(96,72,190),(34,34,38),{"face_style":"885face","door_pos":[1,28],"slit":True,"band_y":12},480,(60,66,54),0),
 ("e815","815系","815 Series","1999-10-01",120,3,"commuter",(198,207,216),(198,44,54),(52,54,60),{"face_style":"kyushuface","door_pos":[2,13,24],"door_color":(198,44,54),"band_y":None},440,(130,138,120),0),
 ("k283","キハ283系","KiHa 283 Series","1997-03-22",130,2,"express",STEEL,(0,102,172),(0,158,110),{"face_style":"k283face","face":(30,84,196),"door_pos":[1,28],"band2":True,"band_y":10},660,(56,60,50),1),
]
LOCOS = [
 ("dd200","DD200形","DD200","2017-08-01",110,(208,44,38),(240,240,240),895,59,182),
 ("de11","DE11形","DE11","1968-04-01",85,(202,54,40),(240,240,240),919,55,150),
]
LOCO_EXTRA = {"dd200": {"roof": (208,44,38), "stack": True, "deck": (235,235,238), "skirt": (70,72,78), "door_pos": [4, 15, 27, 39]},
              "de11": {"roof": (150,152,156), "lower": (128,132,138), "grilles": True, "skirt": (90,94,100), "door_pos": [4, 15, 27, 39]}}
KINDS = [("cabmotor","クモハ","Control Motor",1,40),("midmotor","モハ","Motor",1,38),
         ("midtrailer","サハ","Trailer",0,31),("cabtrailer","クハ","Control Trailer",0,34)]

def style_of(s):
    st = {"body": s[7], "c1": s[8], "c2": s[9], "doors": s[5], "style": s[6]}
    st.update(s[10])
    st.setdefault("door_pos", [1, 9, 17, 25] if s[5] == 4 else [2, 13, 24] if s[5] == 3 else [1, 28])
    return st

for s in S:
    st = style_of(s)
    for kind, *_ in KINDS:
        car_sheet(st, kind).save(f"gfx/{s[0]}_{kind}.png")
    purchase(st, f"gfx/{s[0]}_purchase.png")
for L in LOCOS:
    st = {"body": L[5], "c1": L[6], "body_hi": L[5], "roof": (96, 98, 102), "door_pos": [4, 15, 27, 39]}
    st.update(LOCO_EXTRA.get(L[0], {}))
    loco_sheet(st).save(f"gfx/{L[0]}.png")
    purchase({"body": L[5], "c1": L[6], "c2": L[6], "body_hi": L[5]}, f"gfx/{L[0]}_purchase.png")
print("sprites done")

# ---------- NML ----------
def veh_block(vid, sheet, purchase_sheet, name_en, intro, speed, power_kw, weight, cap, diesel, te=0):
    rt = "DIESEL_RAIL" if diesel else "ELEC_RAIL"
    pw = f"power: {power_kw} kW;" if power_kw else ""
    te_s = f"tractive_effort_coefficient: 0.30;" if te else ""
    return f"""
item(FEAT_TRAINS, {vid}, {1000 + abs(hash(vid)) % 20000}) {{
  property {{
    name: string(STR_NAME_{vid.upper()});
    climates_available: ALL_CLIMATES;
    introduction_date: date({intro.replace('-', ', ')});
    refittable_cargo_classes: bitmask(CC_PASSENGERS);
    cargo_allow_refit: [PASS];
    cargo_capacity: {cap};
    loading_speed: 12;
    engine_class: {"ENGINE_CLASS_DIESEL" if diesel else "ENGINE_CLASS_ELECTRIC"};
    power: {power_kw} kW;
    weight: {weight} ton;
    speed: {speed} km/h;
    tractive_effort_coefficient: 0.30;
    running_cost_factor: {120 if power_kw else 80};
    cost_factor: {200 if power_kw else 150};
    track_type: {rt};
    dual_headed: 0;
    length: 8;
    misc_flags: bitmask(TRAIN_FLAG_2CC);
    extra_weight_per_wagon: 0 ton;
    refit_cost: 0;
    ai_engine_rank: 100;
    ai_special_flag: 0;
  }}
  graphics {{
    default: spr_{vid};
    purchase: spr_{vid}_purchase;
    can_attach_wagon: sw_attach_{vid};
  }}
}}
spritelayer(FEAT_TRAINS) {{ }} // placeholder removed below
"""

nml = """grf {
  grfid: "JPM1";
  name: string(STR_GRF_NAME);
  desc: string(STR_GRF_DESC);
  version: 6;
  min_compatible_version: 1;
}
cargotable { PASS }
railtypetable {
  ELEC_RAIL: [NAAD, NAAE, NABE, ELNG, ELRL],
  DIESEL_RAIL: [RAIL, NAAD, NAAE, NABE, ELNG, ELRL]
}
"""
en = {"STR_GRF_NAME": "JP+ Missing Pack Vol.1 (JR/JNR 1980-2025)",
      "STR_GRF_DESC": "Original add-on filling gaps in the JP+ sets: JR/JNR EMUs, DMUs and diesel locomotives not included in JP+. Not affiliated with the JP+ team."}
ja = {"STR_GRF_NAME": "JP+ 欠け補完パック Vol.1（JR・国鉄 1980-2025）",
      "STR_GRF_DESC": "JP+系統に未収録のJR・国鉄の電車・気動車・ディーゼル機関車を補う自作アドオン。JP+チームとは無関係です。"}

tmpl = ('spriteset(spr_%s, "gfx/%s.png") { template_8v() }\n'
        'spriteset(spr_%s_purchase, "gfx/%s_purchase.png") { tmpl_purchase() }\n')
nml += """
template tmpl_purchase() { [0, 0, 54, 14, -27, -7] }
template template_8v() {
  [1, 1, 8, 24, -3, -16]
  [10, 1, 22, 20, -13, -13]
  [33, 1, 32, 17, -14, -13]
  [66, 1, 22, 20, -5, -12]
  [89, 1, 8, 24, -3, -16]
  [98, 1, 22, 20, -13, -13]
  [121, 1, 32, 17, -14, -13]
  [154, 1, 22, 20, -5, -12]
}
"""
attach_switches = {}
for s in S:
    sid = s[0]
    ids = [f"{sid}_{k[0]}" for k in KINDS]
    swname = f"sw_attach_{sid}"
    cases = "\n".join(f"    {v}: return CB_RESULT_ATTACH_ALLOW;" for v in ids)
    nml += f"""
switch(FEAT_TRAINS, SELF, {swname}, vehicle_type_id) {{
{cases}
    return string(STR_ATTACH_ERROR);
}}
"""
    attach_switches[sid] = swname
    for (kind, jkind, ekind, powered, wt), vid in zip(KINDS, ids):
        cap = s[12][0] if kind == "cabmotor" else s[12][1] if kind in ("midmotor", "midtrailer") else s[12][2]
        pw = s[11] if powered else 0
        if s[13] and kind in ("midtrailer", "cabtrailer"): pw = 500  # KiHa 283: all cars powered
        nml += tmpl % (vid, f"{sid}_{kind}", vid, sid)
        blk = veh_block(vid, "", "", "", s[3], s[4], pw, wt, cap, s[13])
        blk = blk.replace("spritelayer(FEAT_TRAINS) { } // placeholder removed below\n", "")
        blk = blk.replace(f"sw_attach_{vid}", swname)
        nml += blk
        en[f"STR_NAME_{vid.upper()}"] = f"{s[2]} {ekind}"
        ja[f"STR_NAME_{vid.upper()}"] = f"{s[1]} {jkind}"
        en[f"STR_DESC_{vid.upper()}"] = f"{s[2]} ({s[3][:4]}-). Max {s[4]} km/h."
        ja[f"STR_DESC_{vid.upper()}"] = f"{s[1]}（{s[3][:4]}年〜）。最高{s[4]}km/h。"
for L in LOCOS:
    vid = L[0]
    nml += tmpl % (vid, vid, vid, vid)
    blk = veh_block(vid, "", "", "", L[3], L[4], L[7], L[8], 0, 1, te=1)
    blk = blk.replace("spritelayer(FEAT_TRAINS) { } // placeholder removed below\n", "")
    blk = blk.replace("refittable_cargo_classes: bitmask(CC_PASSENGERS);", "refittable_cargo_classes: bitmask();")
    blk = blk.replace("cargo_allow_refit: [PASS];", "")
    blk = blk.replace("cargo_capacity: 0;", "cargo_capacity: 0;")
    blk = blk.replace(f"sw_attach_{vid};", "CB_RESULT_ATTACH_ALLOW;")
    nml += blk
    en[f"STR_NAME_{vid.upper()}"] = L[2]; ja[f"STR_NAME_{vid.upper()}"] = L[1]
    en[f"STR_DESC_{vid.upper()}"] = f"{L[2]} diesel locomotive ({L[3][:4]}-)."
    ja[f"STR_DESC_{vid.upper()}"] = f"{L[1]} ディーゼル機関車（{L[3][:4]}年〜）。"
en["STR_ATTACH_ERROR"] = "Only same-series cars can be attached"
ja["STR_ATTACH_ERROR"] = "同じ系列の車両同士でしか連結できません"

open("pack.nml", "w").write(nml)
for fn, tab, lid in [("lang/english.lng", en, "0x01"), ("lang/japanese.lng", ja, "0x39")]:
    with open(fn, "w") as f:
        f.write(f"##grflangid {lid}\n\n")
        for k, v in tab.items():
            f.write(f"{k}\t:{v}\n")
print("nml + lang written", len(nml))
