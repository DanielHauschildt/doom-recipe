#!/usr/bin/env python3
"""Add the rules of the variants hotfoot, necromancer, noir and colorwar to an instrumented Chocolate Doom tree (after build.sh).
Usage: overrides.py <chocolate-doom dir>. Choose at run time: DOOM_OVERRIDE=hotfoot|necromancer|noir|colorwar."""
import sys, os
root = sys.argv[1] + "/src/"
def patch(path, *subs):
    s = open(root + path).read()
    for old, new in subs:
        assert s.count(old) == 1, (path, s.count(old), old)
        s = s.replace(old, new)
    open(root + path, "w").write(s)
def within(path, start, end, old, new, count=1):
    s = open(root + path).read()
    i = s.index(start); j = s.index(end, i) + 1
    body = s[i:j]; assert body.count(old) == count, (path, start, body.count(old), old)
    open(root + path, "w").write(s[:i] + body.replace(old, new) + s[j:])

open(root + "override.h", "w").write('''#ifndef OVERRIDE_H
#define OVERRIDE_H
extern int ov_hotfoot, ov_necro, ov_noir, ov_colorwar;
#define MF_THRALL 0x10000000
#define THRALL(m) (ov_necro && ((m)->flags & MF_THRALL))
#endif
''')
open(root + "override.c", "w").write('''#include <stdlib.h>
#include <string.h>
#include "override.h"
int ov_hotfoot, ov_necro, ov_noir, ov_colorwar;
__attribute__((constructor)) static void ov_init(void)
{
    const char *s = getenv("DOOM_OVERRIDE");
    if (!s || !*s) return;
    ov_hotfoot = !strcmp(s, "hotfoot"); ov_necro = !strcmp(s, "necromancer"); ov_noir = !strcmp(s, "noir"); ov_colorwar = !strcmp(s, "colorwar");
    if (!ov_hotfoot && !ov_necro && !ov_noir && !ov_colorwar) abort();
}
''')
patch("CMakeLists.txt", ("z_zone.c            z_zone.h", "z_zone.c            z_zone.h\n    override.c          override.h"))
INC = '#include "override.h"\n'
for f in ("doom/p_tick.c", "doom/p_mobj.c", "doom/p_inter.c", "doom/p_enemy.c", "doom/p_map.c",
          "doom/r_plane.c", "doom/r_segs.c", "doom/r_things.c", "i_video.c"):
    s = open(root + f).read(); i = s.index("#include"); open(root + f, "w").write(s[:i] + INC + s[i:])

# hotfoot
patch("doom/p_tick.c", ('#include "doomstat.h"\n', '#include "doomstat.h"\n#include "d_event.h"\n'))
patch("doom/p_tick.c",
 ("void P_Ticker (void)\n{\n    int\t\ti;\n", '''static void P_RunFrozen (void)
{
    thinker_t *t = thinkercap.next, *n;
    while (t != &thinkercap)
    {
        if (t->function.acv == (actionf_v)(-1))
        {
            n = t->next; t->next->prev = t->prev; t->prev->next = t->next;
        }
        else
        {
            if (t->function.acp1 == (actionf_p1) P_MobjThinker && ((mobj_t *) t)->player)
                t->function.acp1 (t);
            n = t->next;
        }
        t = n;
    }
}

void P_Ticker (void)
{
    int		i;
    int		world = 1;
'''),
 ("    for (i=0 ; i<MAXPLAYERS ; i++)\n\tif (playeringame[i])\n\t    P_PlayerThink", '''    if (ov_hotfoot)
    {
        world = (leveltime & 7) == 0;
        for (i=0 ; i<MAXPLAYERS ; i++)
            if (playeringame[i])
            {
                ticcmd_t *c = &players[i].cmd;
                if (players[i].playerstate != PST_LIVE || c->forwardmove || c->sidemove) world = 1;
                if (!(c->buttons & BT_SPECIAL) && (c->buttons & (BT_ATTACK|BT_USE|BT_CHANGE))) world = 1;
            }
    }
    for (i=0 ; i<MAXPLAYERS ; i++)
	if (playeringame[i])
	    P_PlayerThink'''),
 ("    P_RunThinkers ();\n    P_UpdateSpecials ();\n    P_RespawnSpecials ();\n",
  "    if (world)\n    {\n    P_RunThinkers ();\n    P_UpdateSpecials ();\n    P_RespawnSpecials ();\n    }\n    else P_RunFrozen ();\n"))

# necromancer
patch("doom/p_mobj.c", ("\t// check for nightmare respawn\n", '''	if (ov_necro && (mobj->flags & MF_CORPSE) && !(mobj->flags & MF_THRALL)
	    && mobj->info->raisestate != S_NULL && mobj->height != 0)
	{
	    boolean ok;
	    if (++mobj->movecount < 175) return;
	    if (leveltime & 15) return;
	    mobj->height <<= 2;
	    ok = P_CheckPosition (mobj, mobj->x, mobj->y);
	    mobj->height >>= 2;
	    if (!ok) return;
	    S_StartSound (mobj, sfx_slop);
	    P_SetMobjState (mobj, mobj->info->raisestate);
	    mobj->height <<= 2;
	    mobj->flags = (mobj->info->flags & ~MF_COUNTKILL) | MF_THRALL;
	    mobj->health = mobj->info->spawnhealth;
	    mobj->target = NULL;
	    mobj->threshold = 0;
	    mobj->movecount = 0;
	    return;
	}
	// check for nightmare respawn
'''))
patch("doom/p_inter.c",
 ("    target->flags &= ~(MF_SHOOTABLE|MF_FLOAT|MF_SKULLFLY);", "    if (ov_necro) target->movecount = 0;\n    target->flags &= ~(MF_SHOOTABLE|MF_FLOAT|MF_SKULLFLY);"),
 ("    // Drop stuff.\n", "    if (THRALL(target)) return;\n    // Drop stuff.\n"),
 ("    if (target->health <= 0)\n\treturn;\n", "    if (target->health <= 0)\n\treturn;\n    if (source && THRALL(source) && (target->player || THRALL(target)))\n\treturn;\n"),
 ("\t && source->type != MT_VILE)", "\t && source->type != MT_VILE\n\t && !(THRALL(target) && (source->player || THRALL(source))))"))
within("doom/p_enemy.c", "\nP_LookForPlayers\n", "\n}", "    c = 0;\n", '''    if (THRALL(actor))
    {
        thinker_t *th; mobj_t *best = NULL; fixed_t bestdist = 1024*FRACUNIT;
        for (th = thinkercap.next; th != &thinkercap; th = th->next)
        {
            mobj_t *m = (mobj_t *) th;
            if (th->function.acp1 != (actionf_p1) P_MobjThinker) continue;
            if (m == actor || m->health <= 0) continue;
            if (!(m->flags & MF_SHOOTABLE) || !(m->flags & MF_COUNTKILL) || THRALL(m)) continue;
            dist = P_AproxDistance (m->x - actor->x, m->y - actor->y);
            if (dist >= bestdist || !P_CheckSight (actor, m)) continue;
            best = m; bestdist = dist;
        }
        if (!best) return false;
        actor->target = best;
        return true;
    }

    c = 0;
''')
within("doom/p_enemy.c", "\nvoid A_Look (", "\n}", "    if (targ\n", "    if (THRALL(actor)) targ = NULL;\n    if (targ\n")
within("doom/p_enemy.c", "\nA_PainShootSkull\n", "\n}", "    newmobj->target = actor->target;", "    if (THRALL(actor)) newmobj->flags |= MF_THRALL;\n    newmobj->target = actor->target;")
within("doom/p_enemy.c", "\nvoid A_BossDeath (", "\n}", "    if ( gamemode == commercial)\n    {\n\tif (gamemap != 7)", "    if (THRALL(mo)) return;\n    if ( gamemode == commercial)\n    {\n\tif (gamemap != 7)")
within("doom/p_enemy.c", "\nvoid A_BossDeath (", "\n}", "\tif (mo2 != mo\n", "\tif (mo2 != mo && !THRALL(mo2)\n")
within("doom/p_map.c", "\nboolean PIT_CheckThing (" if "\nboolean PIT_CheckThing (" in open(root+"doom/p_map.c").read() else "PIT_CheckThing (mobj_t* thing)\n", "\n}", "\tif (tmthing->target \n", "\tif (tmthing->target && !THRALL(tmthing->target) == !THRALL(thing)\n")
within("doom/r_things.c", "R_ProjectSprite (", "\n}", "thing->frame & FF_FULLBRIGHT)", "(thing->frame & FF_FULLBRIGHT) || THRALL(thing))")

# noir
patch("i_video.c", ("void I_SetPalette (byte *doompalette)\n{\n    int i;\n", '''void I_SetPalette (byte *doompalette)
{
    int i;
    static byte noir[768];

    if (ov_noir)
    {
        for (i=0; i<256; ++i)
        {
            int r = doompalette[i*3], g = doompalette[i*3+1], b = doompalette[i*3+2], y;
            if (r >= 80 && r >= 2*g && r >= 2*b) { g >>= 2; b >>= 2; }
            else
            {
                y = (77*r + 150*g + 29*b) >> 8;
                y = y < 128 ? (y*y) >> 7 : 255 - (((255-y)*(255-y)) >> 7);
                r = g = b = y;
            }
            noir[i*3] = r; noir[i*3+1] = g; noir[i*3+2] = b;
        }
        doompalette = noir;
    }
'''))
LIGHT = ">> LIGHTSEGSHIFT)+extralight"
for f, n in (("doom/r_plane.c", 1), ("doom/r_segs.c", 2), ("doom/r_things.c", 1)):
    s = open(root + f).read(); assert s.count(LIGHT) == n, (f, s.count(LIGHT))
    open(root + f, "w").write(s.replace(LIGHT, LIGHT + " - 2*ov_noir"))
patch("doom/r_things.c", ("\t+extralight;", "\t+extralight - 2*ov_noir;"))
# colorwar (rules in colorwar.c)
import shutil
here = os.path.dirname(os.path.abspath(__file__))
for f in ("colorwar.c", "colorwar.h", "colorwar-bot.c"): shutil.copy(os.path.join(here, f), root + "doom/" + f)
patch("doom/CMakeLists.txt", ("            statehash.c", "            statehash.c\n            colorwar.c        colorwar.h        colorwar-bot.c"))
for f in ("p_tick", "p_mobj", "p_inter", "p_enemy", "p_map", "p_user", "p_pspr", "p_setup", "g_game"):
    f = "doom/%s.c" % f
    s = open(root + f).read(); i = s.rindex("\n#include", 0, s.index("\n{")) + 1; i = s.index("\n", i) + 1
    open(root + f, "w").write(s[:i] + '#include "colorwar.h"\n' + s[i:])
patch("doom/p_setup.c", ("    P_SpawnSpecials ();\n", "    P_SpawnSpecials ();\n    PT_Level ();\n"))
patch("doom/p_tick.c", ("    leveltime++;	\n", "    leveltime++;	\n    PT_EndTic ();\n"))
within("doom/g_game.c", "\nvoid G_PlayerReborn (", "\n}", "	p->maxammo[i] = maxammo[i]; \n", "	p->maxammo[i] = maxammo[i]; \n    if (ov_colorwar) PT_Reborn (p);\n")
patch("doom/p_user.c",
 ("    if (player->mo->reactiontime)\n", "    if (ov_colorwar) PT_Player (player);\n    if (player->mo->reactiontime)\n"),
 ("cmd->forwardmove*2048)", "ov_colorwar ? PT_Push (player, cmd->forwardmove*2048) : cmd->forwardmove*2048)"),
 ("cmd->sidemove*2048)", "ov_colorwar ? PT_Push (player, cmd->sidemove*2048) : cmd->sidemove*2048)"),
 ("	if (player->weaponowned[newweapon]\n", "	if (player->weaponowned[newweapon]\n	    && !(ov_colorwar && newweapon == wp_bfg && pt[player-players].meter < 100)\n"))
within("doom/p_mobj.c", "\nvoid P_XYMovement (", "\n}", "ymove > MAXMOVE/2)", "ymove > MAXMOVE/2\n	    || (ov_colorwar && player && (xmove < -MAXMOVE/2 || ymove < -MAXMOVE/2)))")
within("doom/p_mobj.c", "\nvoid P_ExplodeMissile (", "\n}", "    mo->momx = mo->momy = mo->momz = 0;\n", "    if (ov_colorwar) PT_Explode (mo);\n    mo->momx = mo->momy = mo->momz = 0;\n")
within("doom/p_mobj.c", "\nvoid P_MobjThinker (", "\n}", "    if ( (mobj->z != mobj->floorz)\n", "    if (ov_colorwar) PT_Trail (mobj);\n    if ( (mobj->z != mobj->floorz)\n")
within("doom/p_mobj.c", "\nvoid P_MobjThinker (", "\n}", "	if (! (mobj->flags & MF_COUNTKILL) )", "	if (ov_colorwar && (mobj->flags & MF_SURRENDERED)) return;\n	if (! (mobj->flags & MF_COUNTKILL) )")
within("doom/g_game.c", "\nvoid G_ReadDemoTiccmd (", "\n}", "    cmd->buttons = (unsigned char)*demo_p++; \n", "    cmd->buttons = (unsigned char)*demo_p++; \n    { extern void BOT_Cmd (ticcmd_t *); BOT_Cmd (cmd); }\n")
# damage
within("doom/p_inter.c", "\nP_DamageMobj\n", "\n}", "    if ( !(target->flags & MF_SHOOTABLE) )\n", "    if (ov_colorwar && target->player && target->player->mo != target) return;\n    if ( !(target->flags & MF_SHOOTABLE) )\n")
within("doom/p_inter.c", "\nP_DamageMobj\n", "\n}", "	if ( damage < 1000\n", "	if (ov_colorwar && pt[player-players].protect) return;\n	if ( damage < 1000\n")
within("doom/p_inter.c", "\nP_DamageMobj\n", "\n}", "    // do the damage	\n", "    if (ov_colorwar && player && !player->health) { PT_Cover (player, source); return; }\n    // do the damage	\n")
within("doom/p_inter.c", "\nP_DamageMobj\n", "\n}", "	P_KillMobj (source, target);\n", "	if (ov_colorwar && PT_IsMonster (target)) { PT_Surrender (target, inflictor, source); return; }\n	P_KillMobj (source, target);\n")
# pickups
within("doom/p_inter.c", "\nP_GiveWeapon\n", "\n}", "    if (netgame\n", """    if (ov_colorwar)
    {
	if (weapon == wp_bfg)
	{
	    if (gamemode == shareware || pt[player-players].meter >= 100) return false;
	    pt[player-players].meter = 100;
	    return true;
	}
	if (netgame && deathmatch != 2 && !dropped)
	{
	    if (player->weaponowned[weapon]) return false;
	    player->bonuscount += BONUSADD;
	    player->weaponowned[weapon] = true;
	    PT_Tank (player, 40);
	    player->pendingweapon = weapon;
	    if (player == &players[consoleplayer]) S_StartSound (NULL, sfx_wpnup);
	    return false;
	}
	gaveammo = PT_Tank (player, dropped ? 20 : 40);
	gaveweapon = !player->weaponowned[weapon];
	if (gaveweapon) { player->weaponowned[weapon] = true; player->pendingweapon = weapon; }
	return gaveweapon || gaveammo;
    }
    if (netgame
""")
within("doom/p_inter.c", "\nP_GiveAmmo\n", "\n}", "    if ( player->ammo[ammo] ==", "    if (ov_colorwar) return PT_Tank (player, num > 1 ? 80 : num ? 20 : 10);\n    if ( player->ammo[ammo] ==")
patch("doom/p_inter.c", ("	for (i=0 ; i<NUMAMMO ; i++)\n	    P_GiveAmmo (player, i, 1);\n", "	if (ov_colorwar) player->ammo[am_clip] = player->maxammo[am_clip];\n	else\n	for (i=0 ; i<NUMAMMO ; i++)\n	    P_GiveAmmo (player, i, 1);\n"))
# collisions and shots
patch("doom/p_map.c",
 ("	return !solid;\n    }\n	\n    return !(thing->flags & MF_SOLID);", """	return !solid;
    }
    if (ov_colorwar && thing->player && tmthing->player
	&& abs(thing->x - tmthing->x) < blockdist && abs(thing->y - tmthing->y) < blockdist) return true;
    return !(thing->flags & MF_SOLID);"""),
 ("	P_DamageMobj (thing, tmthing, tmthing, damage);\n", "	if (ov_colorwar) PT_Splat (thing->x, thing->y, 32, THEIRS, NULL);\n	P_DamageMobj (thing, tmthing, tmthing, damage);\n"),
 ("	if (li->frontsector->ceilingpic == skyflatnum)\n", "	if (ov_colorwar) paint_hit (x, y, frac);\n	if (li->frontsector->ceilingpic == skyflatnum)\n"),
 ("    // Spawn bullet puffs or blod spots,\n", "    if (ov_colorwar) paint_hit (x, y, frac);\n    // Spawn bullet puffs or blod spots,\n"),
 ("    // keep checking (crush other things)	\n", "    // keep checking (crush other things)	\n"),
 ("    // crunch bodies to giblets\n", "    if (ov_colorwar && (thing->flags & MF_SURRENDERED)) return true;\n    // crunch bodies to giblets\n"),
 ("boolean PTR_ShootTraverse (intercept_t* in)\n", """static angle_t paint_angle; static int paint_washit;
static void paint_hit (fixed_t x, fixed_t y, fixed_t frac)
{
    if (attackrange != MISSILERANGE) return;
    paint_washit = 1;
    if (shootthing->player) PT_Drips (shootthing, paint_angle, frac);
    PT_Splat (x, y, shootthing->player ? pt_bulletradius : 24, shootthing->player ? YOURS : THEIRS, shootthing->player);
}

boolean PTR_ShootTraverse (intercept_t* in)
"""))
within("doom/p_map.c", "\nP_LineAttack\n", "\n}", "    angle >>= ANGLETOFINESHIFT;\n", "    paint_angle = angle; paint_washit = 0;\n    angle >>= ANGLETOFINESHIFT;\n")
within("doom/p_map.c", "\nP_LineAttack\n", "\n}", "		     PTR_ShootTraverse );", "		     PTR_ShootTraverse );\n    if (ov_colorwar && !paint_washit && t1->player && distance == MISSILERANGE) PT_Drips (t1, paint_angle, -1);")
# weapons
W = "doom/p_pspr.c"
within(W, "\nboolean P_CheckAmmo (", "\n}", "    ammo = weaponinfo", "    if (ov_colorwar) return PT_Enough (player);\n    ammo = weaponinfo")
within(W, "\nA_WeaponReady\n", "\n}", "    // check for change\n", "    if (ov_colorwar && player->readyweapon == wp_bfg && player->pendingweapon == wp_nochange\n	&& pt[player-players].meter < 100) PT_LeaveBFG (player);\n    // check for change\n")
within(W, "\nA_WeaponReady\n", "\n}", "    if (player->cmd.buttons & BT_ATTACK)\n    {\n", "    if (ov_colorwar && (player->cmd.buttons & BT_ATTACK) && !PT_Enough (player))\n    {\n	if (!player->attackdown) S_StartSound (player->mo, sfx_noway);\n	player->attackdown = true;\n    }\n    else if (player->cmd.buttons & BT_ATTACK)\n    {\n")
within(W, "\nvoid A_ReFire\n", "\n}", "	 && player->health)\n", "	 && player->health && (!ov_colorwar || PT_Enough (player)))\n")
within(W, "\nstatic void DecreaseAmmo(", "\n}", "    if (ammonum < NUMAMMO)\n", "    if (ov_colorwar) { player->ammo[am_clip] -= PT_Cost (player); return; }\n    if (ammonum < NUMAMMO)\n")
within(W, "\nA_FireBFG\n", "\n}", "    P_SpawnPlayerMissile (player->mo, MT_BFG);\n", "    if (ov_colorwar) pt[player-players].meter = pt[player-players].points = 0;\n    P_SpawnPlayerMissile (player->mo, MT_BFG);\n    if (ov_colorwar) PT_LeaveBFG (player);\n")
within(W, "\nA_FireCGun\n", "\n}", "    S_StartSound (player->mo, sfx_pistol);\n\n    if (!player->ammo[weaponinfo[player->readyweapon].ammo])\n", "    if (ov_colorwar && !PT_Enough (player)) return;\n    S_StartSound (player->mo, sfx_pistol);\n\n    if (!ov_colorwar && !player->ammo[weaponinfo[player->readyweapon].ammo])\n")
within(W, "\nA_Saw\n", "\n}", "    damage = 2*", "    if (ov_colorwar) { if (!PT_Enough (player)) return; player->ammo[am_clip]--; }\n    damage = 2*")
within(W, "\nA_Saw\n", "\n}", "    P_LineAttack (", "    if (ov_colorwar) PT_Blow (player, 48);\n    P_LineAttack (")
within(W, "\nA_Punch\n", "\n}", "    P_LineAttack (", "    if (ov_colorwar) PT_Blow (player, 24);\n    P_LineAttack (")
for f, r in (("A_FirePistol", 32), ("A_FireShotgun", 24), ("A_FireShotgun2", 24), ("A_FireCGun", 32)):
    within(W, "\n%s\n" % f, "\n}", "    P_BulletSlope (player->mo);\n", "    pt_bulletradius = %d;\n    P_BulletSlope (player->mo);\n" % r)
within(W, "\nvoid A_BFGSpray (", "\n}", "	P_DamageMobj (linetarget, mo->target,mo->target, damage);\n", "	if (ov_colorwar) PT_Splat (linetarget->x, linetarget->y, 96, YOURS, NULL);\n	pt_spray = 1;\n	P_DamageMobj (linetarget, mo->target,mo->target, damage);\n	pt_spray = 0;\n")
# monsters
E = "doom/p_enemy.c"
s = open(root + E).read(); assert s.count("P_CheckSight (") == 10
s = s.replace("P_CheckSight (", "PT_Sees (")
i = s.index("void A_VileAttack ("); s = s[:i] + s[i:].replace("    P_DamageMobj (actor->target, actor, actor, 20);", "    if (ov_colorwar) PT_Splat (actor->target->x, actor->target->y, 96, THEIRS, NULL);\n    P_DamageMobj (actor->target, actor, actor, 20);\n    if (ov_colorwar && !actor->target) return;", 1)
D = "P_DamageMobj (actor->target, actor, actor, damage);"; assert s.count(D) == 5
s = s.replace(D, "{ if (ov_colorwar) PT_Splat (actor->target->x, actor->target->y, 32, THEIRS, NULL); " + D + " }")
open(root + E, "w").write(s)
within(E, "\nboolean P_Move (", "\n}", "actor->info->speed*", "PT_Speed (actor)*", 2)
within(E, "\nvoid A_Explode (", "\n}", "    P_RadiusAttack", "    if (ov_colorwar) PT_Barrel (thingy);\n    P_RadiusAttack")
# state check
patch("doom/statehash.c",
 ('#include "r_state.h"\n', '#include "r_state.h"\n#include "colorwar.h"\n'),
 ("void SH_Init(void)\n", """static u32 sec_K(void)
{
    u32 h = h_new(); int n[3] = {0, 0, 0};
    for (int i = 0; i < pt_cols * pt_rows; i++) n[pt_sq[i]]++;
    F(pt_inside); F(n[1]); F(n[2]); F(pt_countdown);
    for (int i = 0; i < MAXPLAYERS; i++) if (playeringame[i])
    { F(pt[i].meter); F(pt[i].points); F(pt[i].dive); F(pt[i].protect); F(pt[i].covered); F(pt[i].giveup); F(pt[i].holduse); }
    for (int i = 0; i < pt_cols * pt_rows; i++) F(pt_sq[i]);
    return h;
}

void SH_Init(void)
"""),
 ("    if (dump) { fputs(\"]}", "    u32 k = 0; if (ov_colorwar) { if (dump) fputs(\"],\\\"K\\\":[\", dump); first_in_record = 1; k = sec_K(); }\n    if (dump) { fputs(\"]}"),
 ("h = h_i32(h, t);\n", "h = h_i32(h, t);\n    if (ov_colorwar) h = h_i32(h, k);\n    char ks[16] = \"\"; if (ov_colorwar) snprintf(ks, sizeof ks, \" K=%08x\", k);\n"),
 ("T=%08x ALL", "T=%08x%s ALL"), ("m, s, l, t, h);", "m, s, l, t, ks, h);"))
print("overrides added")
