#!/usr/bin/env python3
"""Turn the tables that extract_tables.py wrote into data/ with plain labels and no source names.
plain_data.py <extracted-dir> <out-dir> [map-file]. The map file lists old and new names, for people who rewrite
chapters. It isn't part of the spec and must not reach a build agent."""
import json, os, re, sys
src, out = sys.argv[1], sys.argv[2]
L = lambda n: json.load(open(f"{src}/{n}.json"))["data"]
info, states, sfx, music = L("mobjinfo"), L("states"), L("sfx"), L("music")
names = {}

BY_INDEX = """player|zombieman|shotgun guy|arch-vile|arch-vile fire|revenant|revenant missile|smoke|mancubus|mancubus shot|chaingunner|imp|demon|spectre|cacodemon|baron|baron shot|hell knight|lost soul|spider mastermind|arachnotron|cyberdemon|pain elemental|SS soldier|Commander Keen|Icon of Sin|cube spitter|cube target|spawn cube|spawn fire|barrel|imp shot|cacodemon shot|rocket|plasma shot|BFG shot|arachnotron shot|bullet puff|blood|teleport fog|item fog|teleport destination|BFG hit""".split("|")
BY_NUMBER = {2018:"green armor",2019:"blue armor",2014:"health bonus",2015:"armor bonus",5:"blue keycard",13:"red keycard",6:"yellow keycard",39:"yellow skull key",38:"red skull key",40:"blue skull key",2011:"stimpack",2012:"medikit",2013:"soulsphere",2022:"invulnerability",2023:"berserk pack",2024:"partial invisibility",2025:"radiation suit",2026:"computer map",2045:"light visor",83:"megasphere",2007:"clip",2048:"box of bullets",2010:"rocket pickup",2046:"box of rockets",2047:"energy cell",17:"cell pack",2008:"shells",2049:"box of shells",8:"backpack",2006:"BFG pickup",2002:"chaingun pickup",2005:"chainsaw pickup",2003:"rocket launcher pickup",2004:"plasma rifle pickup",2001:"shotgun pickup",82:"super shotgun pickup",85:"tall tech lamp",86:"short tech lamp",2028:"floor lamp",30:"tall green column",31:"short green column",32:"tall red column",33:"short red column",37:"red column with skull",36:"green column with heart",41:"evil eye",42:"floating skulls",43:"burnt tree",44:"tall blue torch",45:"tall green torch",46:"tall red torch",55:"short blue torch",56:"short green torch",57:"short red torch",47:"brown stump",48:"tech pillar",34:"candle",35:"candelabra",49:"twitching body",50:"hanging victim, arms out",51:"hanging victim, one leg",52:"hanging pair of legs",53:"hanging leg",59:"hanging victim, arms out, passable",60:"hanging pair of legs, passable",61:"hanging victim, one leg, passable",62:"hanging leg, passable",63:"twitching body, passable",22:"dead cacodemon",15:"dead player",18:"dead zombieman",21:"dead demon",23:"dead lost soul",20:"dead imp",19:"dead shotgun guy",10:"bloody mess",12:"bloody mess 2",28:"skull shish kebab",24:"pool of blood and flesh",27:"skull on a pole",29:"skulls and candles",25:"impaled body",26:"twitching impaled body",54:"big brown tree",70:"burning barrel",73:"hanging, no guts",74:"hanging, no guts or brain",75:"hanging torso, looking down",76:"hanging torso, open skull",77:"hanging torso, looking up",78:"hanging torso, no brain",79:"pool of blood",80:"small pool of blood",81:"pool of brains"}
def thing(x): return BY_INDEX[x["index"]] if x["index"] < len(BY_INDEX) else BY_NUMBER[x["doomednum"]]
for x in info: names[x["name"]] = thing(x)

PRE = {"PUNCH":"fist","PISTOL":"pistol","SGUN":"shotgun","DSGUN":"super shotgun","DSNR":"super shotgun unused","CHAIN":"chaingun","MISSILE":"rocket launcher","SAW":"chainsaw","SAWB":"chainsaw","PLASMA":"plasma rifle","BFG":"BFG",
"BLOOD":"blood","PUFF":"bullet puff","TBALL":"imp shot","RBALL":"cacodemon shot","PLASBALL":"plasma shot","PLASEXP":"plasma shot burst","ROCKET":"rocket","BFGSHOT":"BFG shot","BFGLAND":"BFG shot burst","BFGEXP":"BFG hit","EXPLODE":"rocket burst","TFOG":"teleport fog","IFOG":"item fog","TBALLX":"imp shot burst","RBALLX":"cacodemon shot burst",
"PLAY":"player","POSS":"zombieman","SPOS":"shotgun guy","VILE":"arch-vile","FIRE":"arch-vile fire","SMOKE":"smoke","TRACER":"revenant missile","TRACEEXP":"revenant missile burst","SKEL":"revenant","FATSHOT":"mancubus shot","FATSHOTX":"mancubus shot burst","FATT":"mancubus","CPOS":"chaingunner","TROO":"imp","SARG":"demon","HEAD":"cacodemon","BRBALL":"baron shot","BRBALLX":"baron shot burst","BOSS":"baron","BOS2":"hell knight","SKULL":"lost soul","SPID":"spider mastermind","BSPI":"arachnotron","ARACH_PLAZ":"arachnotron shot","ARACH_PLEX":"arachnotron shot burst","CYBER":"cyberdemon","PAIN":"pain elemental","SSWV":"SS soldier","KEENSTND":"Commander Keen idle","COMMKEEN":"Commander Keen death","KEENPAIN":"Commander Keen pain","BRAIN":"Icon of Sin","BRAINEYE":"cube spitter","BRAINEYESEE":"cube spitter awake","SPAWN":"spawn cube","SPAWNFIRE":"spawn fire","BRAINEXPLODE":"Icon explosion",
"BAR":"barrel","BEXP":"barrel explosion","BBAR":"burning barrel","GIBS":"crushed remains","ARM1":"green armor","ARM2":"blue armor","BON1":"health bonus","BON2":"armor bonus","BKEY":"blue keycard","RKEY":"red keycard","YKEY":"yellow keycard","BSKULL":"blue skull key","RSKULL":"red skull key","YSKULL":"yellow skull key","STIM":"stimpack","MEDI":"medikit","SOUL":"soulsphere","PINV":"invulnerability","PSTR":"berserk pack","PINS":"partial invisibility","MEGA":"megasphere","SUIT":"radiation suit","PMAP":"computer map","PVIS":"light visor"}
PHASE = {"STND":"idle","RUN":"chase","ATK":"attack","PAIN":"pain","DIE":"death","XDIE":"gibbed","RAISE":"raise","HEAL":"heal","FIST":"punch","MISS":"launch","SIGHT":"sight","DOWN":"lower","UP":"raise","FLASH":"flash"}
owner = {}                        # state index -> thing label, for decorations and pickups
for x in info: owner.setdefault(x["spawnstate"], thing(x))
labels, used = [], {}
def base(n):
    if n == "NULL": return "none"
    if n == "LIGHTDONE": return "flash end"
    m = re.match(r"^(ARM[12]|BON[12])([A-E]?)$", n)
    if m: return PRE[m[1]] + (" " + str("ABCDE".index(m[2]) + 2) if m[2] else "")
    m = re.match(r"^(.*?)(\d*)$", n); stem, num = m[1], m[2]
    if n in ("SAWB",): return "chainsaw ready 2"
    if stem in PRE: return PRE[stem] + (" " + num if num else "")
    for ph in sorted(PHASE, key=len, reverse=True):
        for sep in ("_", ""):
            if stem.endswith(sep + ph) and stem[:len(stem)-len(sep+ph)] in PRE:
                return PRE[stem[:len(stem)-len(sep+ph)]] + " " + PHASE[ph] + (" " + num if num else "")
    if n.startswith("BOS2_"):
        return base(n.replace("BOS2", "BOSS")).replace("baron", "hell knight")
    return None
WEAPON = {"fist","pistol","shotgun","super shotgun","chaingun","rocket launcher","chainsaw","plasma rifle","BFG"}
for x in states:
    n = x["name"][2:]; b = base(n)
    if b in WEAPON: b += " ready"
    elif b and x["index"] < 90 and re.match(r"^(" + "|".join(WEAPON) + r") \d+$", b): b = re.sub(r" (\d+)$", r" fire \1", b)
    if not b:
        i = x["index"]
        if i in owner: b = owner[i]
        else: b = re.sub(r" \d+$", "", labels[-1]); b += " 2" if b not in used.get("x", []) else ""; b = re.sub(r" \d+$", "", b)
    if b in used:
        k = 2
        while f"{b} {k}" in used: k += 1
        b = f"{b} {k}"
    used[b] = 1; labels.append(b); names[x["name"]] = b

ACT = {"A_Look":"look for a target","A_Chase":"chase","A_Hoof":"chase with hoof step","A_Metal":"chase with metal step","A_BabyMetal":"chase with arachnotron step","A_FaceTarget":"face target","A_PosAttack":"zombieman shot","A_SPosAttack":"shotgun guy shot","A_CPosAttack":"chaingunner shot","A_CPosRefire":"chaingunner keeps firing","A_SpidRefire":"mastermind keeps firing","A_TroopAttack":"imp attack","A_SargAttack":"demon bite","A_HeadAttack":"cacodemon attack","A_BruisAttack":"baron attack","A_CyberAttack":"cyberdemon rocket","A_BspiAttack":"arachnotron shot","A_SkelWhoosh":"revenant swing","A_SkelFist":"revenant punch","A_SkelMissile":"revenant launch","A_Tracer":"homing","A_FatRaise":"mancubus ready","A_FatAttack1":"mancubus volley 1","A_FatAttack2":"mancubus volley 2","A_FatAttack3":"mancubus volley 3","A_VileChase":"arch-vile chase","A_VileStart":"arch-vile start","A_VileTarget":"arch-vile mark","A_VileAttack":"arch-vile blast","A_Fire":"fire follows","A_FireCrackle":"fire follows with crackle","A_StartFire":"fire starts","A_SkullAttack":"lost soul charge","A_PainAttack":"pain elemental attack","A_PainDie":"pain elemental death","A_Pain":"pain sound","A_Fall":"become passable","A_Scream":"death cry","A_XScream":"gib sound","A_PlayerScream":"player death cry","A_Explode":"explode","A_BossDeath":"last boss","A_KeenDie":"last Keen","A_BrainAwake":"Icon wakes","A_BrainPain":"Icon pain","A_BrainScream":"Icon death explosions","A_BrainDie":"Icon ends level","A_BrainExplode":"Icon explosion again","A_BrainSpit":"spit cube","A_SpawnFly":"cube flies","A_SpawnSound":"cube flies with sound",
"A_WeaponReady":"weapon ready","A_Lower":"lower weapon","A_Raise":"raise weapon","A_ReFire":"refire","A_CheckReload":"check reload","A_GunFlash":"gun flash","A_Punch":"punch","A_Saw":"saw","A_FirePistol":"fire pistol","A_FireShotgun":"fire shotgun","A_FireShotgun2":"fire super shotgun","A_OpenShotgun2":"open super shotgun","A_LoadShotgun2":"load super shotgun","A_CloseShotgun2":"close super shotgun","A_FireCGun":"fire chaingun","A_FireMissile":"fire rocket","A_FirePlasma":"fire plasma","A_BFGsound":"BFG charge sound","A_FireBFG":"fire BFG","A_BFGSpray":"BFG rays","A_Light0":"light off","A_Light1":"light 1","A_Light2":"light 2"}
names.update(ACT)
FLAG = {"MF_SPECIAL":"pickup","MF_SOLID":"solid","MF_SHOOTABLE":"shootable","MF_NOSECTOR":"not in sector list","MF_NOBLOCKMAP":"not in blockmap","MF_AMBUSH":"ambush","MF_JUSTHIT":"just hurt","MF_JUSTATTACKED":"just attacked","MF_SPAWNCEILING":"hangs from ceiling","MF_NOGRAVITY":"no gravity","MF_DROPOFF":"crosses ledges","MF_PICKUP":"picks up items","MF_NOCLIP":"no clipping","MF_SLIDE":"slides","MF_FLOAT":"floats","MF_TELEPORT":"teleporting","MF_MISSILE":"missile","MF_DROPPED":"dropped","MF_SHADOW":"shadowed","MF_NOBLOOD":"no blood","MF_CORPSE":"corpse","MF_INFLOAT":"adjusting height","MF_COUNTKILL":"counts as kill","MF_COUNTITEM":"counts as item","MF_SKULLFLY":"charging","MF_NOTDMATCH":"not in deathmatch","MF_TRANSLATION":"color"}
names.update(FLAG)
WEAP = ["fist","pistol","shotgun","chaingun","rocket launcher","plasma rifle","BFG","chainsaw","super shotgun"]
AMMO = {"am_clip":"bullets","am_shell":"shells","am_cell":"cells","am_misl":"rockets","am_noammo":"none"}
wi = L("weaponinfo"); names.update({w["name"]: WEAP[w["index"]] for w in wi}); names.update(AMMO)
names.update({x["enum"]: x["name"] for x in sfx}); names.update({x["enum"]: x["name"] for x in music})
st = lambda i: {"state": i, "label": labels[i]}
snd = lambda i: sfx[i]["name"] if i else None
T = []
for x in info:
    T.append({"type": x["index"], "label": thing(x), "thing number": None if x["doomednum"] < 0 else x["doomednum"], "health": x["spawnhealth"], "speed": x["speed"], "radius": x["radius"], "height": x["height"], "mass": x["mass"], "damage": x["damage"], "reaction time": x["reactiontime"], "pain chance": x["painchance"],
      "flags": x["flags"], "flag labels": [FLAG[f] for f in x["flags_names"] if f in FLAG],
      **{k: (st(x[o]) if x[o] else None) for k, o in (("first state","spawnstate"),("see state","seestate"),("pain state","painstate"),("melee state","meleestate"),("missile state","missilestate"),("death state","deathstate"),("gib state","xdeathstate"),("raise state","raisestate"))},
      **{k: snd(x[o]) for k, o in (("see sound","seesound"),("attack sound","attacksound"),("pain sound","painsound"),("death sound","deathsound"),("active sound","activesound"))}})
LIC = "Values derived from id Software's GPL release of DOOM, GPLv2. Labels are our own. Values are exact; do not edit by hand."
def w(n, d): json.dump({"_license": LIC, "data": d}, open(f"{out}/{n}.json", "w"), indent=1, ensure_ascii=False)
w("things", T)
w("states", [{"state": x["index"], "label": labels[x["index"]], "sprite": x["sprite"][4:], "sprite number": x["sprite_index"], "frame": x["frame"], "full bright": x["fullbright"], "duration": x["tics"], "action": ACT[x["action"]] if x["action"] else None, "next": x["nextstate_index"], "next label": labels[x["nextstate_index"]], "x offset": x["misc1"], "y offset": x["misc2"]} for x in states])
w("sprites", L("sprnames"))
w("sounds", [{"sound": x["index"], "name": x["name"], "priority": x["priority"], "plays instead": names[x["link"]] if x["link"] else None, "pitch": x["link_pitch"], "volume change": x["link_volume"]} for x in sfx])
w("music", [{"music": x["index"], "name": x["name"]} for x in music])
w("weapons", [{"weapon": x["index"], "label": WEAP[x["index"]], "ammo": AMMO[x["ammo_name"]], "ammo number": x["ammo"], **{k: st(x[o]) for k, o in (("raise state","upstate"),("lower state","downstate"),("ready state","readystate"),("fire state","atkstate"),("flash state","flashstate"))}} for x in wi])
w("flags", {FLAG[k]: v for k, v in L("mobjflags").items() if k in FLAG})
w("sine", L("finesine")); w("tangent", L("finetangent")); w("arctangent", L("tantoangle")); w("random", L("rndtable")); w("gamma", L("gammatable"))
w("switches", [{"off": x["name1"], "on": x["name2"], "game": x["episode"]} for x in L("switches")])
w("animations", [{"kind": "wall texture" if x["istexture"] else "flat", "first": x["startname"], "last": x["endname"], "tics per picture": x["speed"]} for x in L("animdefs")])
if len(sys.argv) > 3: json.dump(names, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
assert len(set(labels)) == len(labels)
