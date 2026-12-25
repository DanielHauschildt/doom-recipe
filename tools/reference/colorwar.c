// Rules of variants/colorwar.md for the reference port (GPLv2, like Chocolate Doom). Game state only: nothing is drawn differently.
// Added by overrides.py, switched on with DOOM_OVERRIDE=colorwar. Saved games don't hold the paint here.
#include <stdlib.h>
#include <string.h>
#include "doomdef.h"
#include "doomstat.h"
#include "d_player.h"
#include "p_local.h"
#include "m_random.h"
#include "r_state.h"
#include "s_sound.h"
#include "g_game.h"
#include "m_bbox.h"
#include "d_event.h"
#include "colorwar.h"


typedef __int128 big;
extern gameaction_t gameaction;
paintplayer_t pt[MAXPLAYERS];
int pt_countdown = -1, pt_bulletradius, pt_spray;
int pt_cols, pt_rows, pt_inside;
unsigned char *pt_sq;
static int col0, row0, started;
static unsigned char *insidemap;

int PT_IsMonster(mobj_t *m) { return (m->info->flags & MF_COUNTKILL) || m->type == MT_SKULL; }

int PT_Square(fixed_t x, fixed_t y)
{
    int c = (x >> 20) - col0, r = (y >> 20) - row0;
    return c < 0 || r < 0 || c >= pt_cols || r >= pt_rows ? 0 : pt_sq[r * pt_cols + c];
}

// 1 = left of a->b, 0 = right or on it
static int left(int64_t ax, int64_t ay, int64_t bx, int64_t by, int64_t px, int64_t py)
{
    return (big)(bx - ax) * (py - ay) - (big)(by - ay) * (px - ax) > 0;
}

int PT_Reach(fixed_t x, fixed_t y, fixed_t tx, fixed_t ty)
{
    int lx = x < tx ? x : tx, hx = x < tx ? tx : x, ly = y < ty ? y : ty, hy = y < ty ? ty : y;
    for (int i = 0; i < numlines; i++)
    {
        line_t *l = &lines[i];
        if (l->bbox[BOXRIGHT] < lx || l->bbox[BOXLEFT] > hx || l->bbox[BOXTOP] < ly || l->bbox[BOXBOTTOM] > hy) continue;
        if (l->sidenum[1] != -1 && l->backsector)
        {
            fixed_t t = l->frontsector->ceilingheight < l->backsector->ceilingheight ? l->frontsector->ceilingheight : l->backsector->ceilingheight;
            fixed_t b = l->frontsector->floorheight > l->backsector->floorheight ? l->frontsector->floorheight : l->backsector->floorheight;
            if (t > b) continue;
        }
        if (left(x, y, tx, ty, l->v1->x, l->v1->y) != left(x, y, tx, ty, l->v2->x, l->v2->y)
            && left(l->v1->x, l->v1->y, l->v2->x, l->v2->y, x, y) != left(l->v1->x, l->v1->y, l->v2->x, l->v2->y, tx, ty))
            return 0;
    }
    return 1;
}

// who: the player who gets the points, or NULL
void PT_Splat(fixed_t x, fixed_t y, int radius, int side, player_t *who)
{
    int64_t rr = (int64_t) radius << 16; rr *= rr;
    int c0 = ((x - (radius << 16)) >> 20) - col0, c1 = ((x + (radius << 16)) >> 20) - col0;
    int r0 = ((y - (radius << 16)) >> 20) - row0, r1 = ((y + (radius << 16)) >> 20) - row0;
    for (int r = r0 < 0 ? 0 : r0; r <= r1 && r < pt_rows; r++)
        for (int c = c0 < 0 ? 0 : c0; c <= c1 && c < pt_cols; c++)
        {
            int i = r * pt_cols + c;
            fixed_t mx = ((c + col0) * 16 + 8) * FRACUNIT, my = ((r + row0) * 16 + 8) * FRACUNIT;
            int64_t dx = (int64_t) mx - x, dy = (int64_t) my - y;
            if (!insidemap[i] || pt_sq[i] == side || dx * dx + dy * dy > rr || !PT_Reach(x, y, mx, my)) continue;
            pt_sq[i] = side;
            if (side == YOURS && who && gamemode != shareware)
            {
                paintplayer_t *p = &pt[who - players];
                if (p->meter < 100 && ++p->points == 40)
                {
                    p->points = 0;
                    if (++p->meter == 100) who->message = "STORM READY";
                }
            }
        }
}

void PT_Level(void)
{
    int x0 = 1 << 30, x1 = -x0, y0 = x0, y1 = -x0, i;
    if (!ov_paint) return;
    for (i = 0; i < numlines; i++)
        for (int k = 0; k < 2; k++)
        {
            vertex_t *v = k ? lines[i].v2 : lines[i].v1;
            int x = v->x >> 20, y = v->y >> 20;
            if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
        }
    col0 = x0; row0 = y0; pt_cols = x1 - x0 + 1; pt_rows = y1 - y0 + 1;
    free(pt_sq); free(insidemap);
    pt_sq = calloc(pt_cols, pt_rows); insidemap = calloc(pt_cols, pt_rows); pt_inside = 0;
    for (int r = 0; r < pt_rows; r++)
    {
        int py2 = ((r + row0) * 16 + 8) * 2 + 1;                        // in half units
        for (int c = 0; c < pt_cols; c++)
        {
            int px2 = ((c + col0) * 16 + 8) * 2, has = 0;
            int64_t bn = 0, bd = 0;                                     // best distance bn/bd
            for (i = 0; i < numlines; i++)
            {
                int64_t ax = (lines[i].v1->x >> 16) * 2, ay = (lines[i].v1->y >> 16) * 2;
                int64_t ex = (lines[i].v2->x >> 16) * 2, ey = (lines[i].v2->y >> 16) * 2;
                if ((ay > py2) == (ey > py2)) continue;
                int64_t d = ey - ay, n = (ax - px2) * d + (py2 - ay) * (ex - ax);
                int up = d > 0;
                if (!up) { d = -d; n = -n; }
                if (n < 0 || (bd && (big) n * bd >= (big) bn * d)) continue;
                bn = n; bd = d;
                has = lines[i].sidenum[up ? 1 : 0] != -1;         // west of a line going north is its back
            }
            if (has) { insidemap[r * pt_cols + c] = 1; pt_inside++; }
        }
    }
    pt_countdown = -1; started = 0;
    for (i = 0; i < MAXPLAYERS; i++) pt[i].dive = pt[i].protect = pt[i].giveup = pt[i].holduse = 0;
    for (thinker_t *t = thinkercap.next; t != &thinkercap; t = t->next)
        if (t->function.acp1 == (actionf_p1) P_MobjThinker && PT_IsMonster((mobj_t *) t)) started = 1;
}

void PT_Reborn(player_t *p)
{
    paintplayer_t *q = &pt[p - players];
    q->meter = q->points = q->covered = 0;
    p->ammo[am_clip] = 200;
    if (gamemode != shareware) p->weaponowned[wp_bfg] = true;
}

// right before step 4 of a player's tic
void PT_Player(player_t *p)
{
    paintplayer_t *q = &pt[p - players];
    mobj_t *mo = p->mo;
    int special = p->cmd.buttons & BT_SPECIAL, b = special ? 0 : p->cmd.buttons;
    if ((b & (BT_USE | BT_DIVE)) == (BT_USE | BT_DIVE) && !netgame)
    {
        if (++q->giveup >= 70) p->playerstate = PST_REBORN;
    }
    else q->giveup = 0;
    if (q->protect) q->protect--;
    q->square = mo->z > mo->floorz ? 0 : PT_Square(mo->x, mo->y);
    q->dive = (b & BT_DIVE) && q->square == YOURS;
    if (q->dive) p->cmd.buttons &= ~BT_ATTACK;
    if (q->square == THEIRS && !(leveltime & 15) && p->health > 50 && !p->powers[pw_ironfeet]) { p->health--; mo->health--; }
    if (q->dive && !(leveltime & 7) && p->health < 100) { p->health++; mo->health++; }
    if (!(leveltime & 15)) PT_Tank(p, 1);
    if (q->dive) PT_Tank(p, 2);
}

int PT_Push(player_t *p, int move)
{
    paintplayer_t *q = &pt[p - players];
    if (q->square == YOURS) return (move * (q->dive ? 7 : 5)) >> 2;
    if (q->square == THEIRS && !p->powers[pw_ironfeet]) return move >> 1;
    return move;
}

int PT_Tank(player_t *p, int n)     // false if it was full
{
    if (p->ammo[am_clip] >= p->maxammo[am_clip]) return 0;
    p->ammo[am_clip] += n;
    if (p->ammo[am_clip] > p->maxammo[am_clip]) p->ammo[am_clip] = p->maxammo[am_clip];
    return 1;
}

int PT_Cost(player_t *p)
{
    static const int cost[NUMWEAPONS] = { 0, 2, 12, 2, 20, 2, 0, 1, 24 };
    return cost[p->readyweapon];
}

int PT_Enough(player_t *p)
{
    return p->readyweapon == wp_bfg ? pt[p - players].meter >= 100 : p->ammo[am_clip] >= PT_Cost(p);
}

void PT_LeaveBFG(player_t *p)
{
    p->pendingweapon = p->weaponowned[wp_plasma] && gamemode != shareware ? wp_plasma
        : p->weaponowned[wp_supershotgun] && gamemode == commercial ? wp_supershotgun
        : p->weaponowned[wp_chaingun] ? wp_chaingun : p->weaponowned[wp_shotgun] ? wp_shotgun : wp_pistol;
}

void PT_Blow(player_t *p, int radius)
{
    mobj_t *mo = p->mo;
    int an = mo->angle >> ANGLETOFINESHIFT;
    fixed_t x = mo->x + 40 * finecosine[an], y = mo->y + 40 * finesine[an];
    if (!PT_Reach(mo->x, mo->y, x, y)) { x = mo->x; y = mo->y; }
    PT_Splat(x, y, radius, YOURS, p);
}

// drips of one of your bullets; frac -1: it hit nothing
void PT_Drips(mobj_t *mo, angle_t angle, fixed_t frac)
{
    int an = angle >> ANGLETOFINESHIFT;
    for (int d = 64; d <= 256; d += 64)
        if (frac == -1 || FixedMul(frac, MISSILERANGE) >= d * FRACUNIT)
            PT_Splat(mo->x + d * finecosine[an], mo->y + d * finesine[an], 16, YOURS, mo->player);
}

void PT_Trail(mobj_t *m)
{
    if (!(m->flags & MF_MISSILE)) return;
    if (m->type == MT_PLASMA) PT_Splat(m->x, m->y, 16, YOURS, m->target ? m->target->player : NULL);
    if (m->type == MT_BFG) PT_Splat(m->x, m->y, 48, YOURS, NULL);
}

void PT_Explode(mobj_t *m)
{
    player_t *who = m->target ? m->target->player : NULL;
    int r = 0, side = THEIRS;
    switch (m->type)
    {
      case MT_ROCKET: if (m->target) r = 128; if (who) side = YOURS; break;
      case MT_PLASMA: r = 40; side = YOURS; break;
      case MT_BFG: r = 192; side = YOURS; who = NULL; break;
      case MT_TROOPSHOT: case MT_HEADSHOT: r = 32; break;
      case MT_BRUISERSHOT: case MT_TRACER: r = 40; break;
      case MT_ARACHPLAZ: r = 24; break;
      case MT_FATSHOT: r = 56; break;
      default: break;
    }
    if (r) PT_Splat(m->x, m->y, r, side, who);
}

void PT_Barrel(mobj_t *m)
{
    player_t *who = m->target ? m->target->player : NULL;
    if (m->type == MT_BARREL) PT_Splat(m->x, m->y, 128, who ? YOURS : THEIRS, who);
}

void A_BossDeath(mobj_t *mo);
void A_KeenDie(mobj_t *mo);

void PT_Surrender(mobj_t *t, mobj_t *inflictor, mobj_t *source)
{
    state_t *st = &states[t->info->painstate];
    int item = -1;
    t->health = 0;
    t->flags &= ~(MF_SOLID | MF_SHOOTABLE | MF_FLOAT | MF_SKULLFLY | MF_NOGRAVITY | MF_SHADOW);
    t->flags |= MF_DROPOFF | MF_SURRENDERED;
    t->momx = t->momy = 0; t->target = NULL;
    if (source && source->player) { if (t->flags & MF_COUNTKILL) source->player->killcount++; }
    else if (!netgame && (t->flags & MF_COUNTKILL)) players[0].killcount++;
    t->state = st; t->tics = -1; t->sprite = st->sprite; t->frame = st->frame;
    if (t->info->painsound) S_StartSound(t, t->info->painsound);
    if (source && source->player)
        PT_Splat(t->x, t->y, 64, YOURS, pt_spray || (inflictor && inflictor->type == MT_BFG) ? NULL : source->player);
    switch (t->type)
    {
      case MT_WOLFSS: case MT_POSSESSED: item = MT_CLIP; break;
      case MT_SHOTGUY: item = MT_SHOTGUN; break;
      case MT_CHAINGUY: item = MT_CHAINGUN; break;
      default: break;
    }
    if (item >= 0) P_SpawnMobj(t->x, t->y, ONFLOORZ, item)->flags |= MF_DROPPED;
    switch (t->type)
    {
      case MT_FATSO: case MT_BABY: case MT_BRUISER: case MT_CYBORG: case MT_SPIDER: A_BossDeath(t); break;
      case MT_KEEN: A_KeenDie(t); break;
      default: break;
    }
}

extern fixed_t tmbbox[4]; extern mobj_t *tmthing; extern int tmflags; extern fixed_t tmx, tmy, tmdropoffz;

void PT_Cover(player_t *p, mobj_t *source)
{
    paintplayer_t *q = &pt[p - players];
    mobj_t *mo = p->mo, *fog, *s_thing = tmthing;
    int s_flags = tmflags, s_num = numspechit;
    fixed_t s_x = tmx, s_y = tmy, s_f = tmfloorz, s_c = tmceilingz, s_d = tmdropoffz, s_box[4], x, y, z;
    line_t *s_line = ceilingline;
    mapthing_t *st = &playerstarts[p - players];
    memcpy(s_box, tmbbox, sizeof s_box);

    if (source && source->player) source->player->frags[p - players]++;
    if (!source) p->frags[p - players]++;
    q->protect = 105;
    PT_Splat(mo->x, mo->y, 96, THEIRS, NULL);
    p->health = mo->health = 100; p->ammo[am_clip] = p->maxammo[am_clip]; mo->target = NULL;
    if (deathmatch && deathmatch_p > deathmatchstarts)
        for (int j = 0; j < 20; j++)
        {
            st = &deathmatchstarts[P_Random() % (deathmatch_p - deathmatchstarts)];
            if (P_CheckPosition(mo, st->x << FRACBITS, st->y << FRACBITS)) break;
        }
    x = mo->x; y = mo->y; z = mo->z;
    if (P_TeleportMove(mo, st->x << FRACBITS, st->y << FRACBITS))
    {
        unsigned an = ANG45 * (st->angle / 45), fa = an >> ANGLETOFINESHIFT;
        mo->z = mo->floorz; p->viewz = mo->z + p->viewheight;
        fog = P_SpawnMobj(x, y, z, MT_TFOG); S_StartSound(fog, sfx_telept);
        fog = P_SpawnMobj(mo->x + 20 * finecosine[fa], mo->y + 20 * finesine[fa], mo->z, MT_TFOG); S_StartSound(fog, sfx_telept);
        mo->reactiontime = 18; mo->angle = an; mo->momx = mo->momy = mo->momz = 0;
    }
    tmthing = s_thing; tmflags = s_flags; numspechit = s_num; tmx = s_x; tmy = s_y;
    tmfloorz = s_f; tmceilingz = s_c; tmdropoffz = s_d; ceilingline = s_line; memcpy(tmbbox, s_box, sizeof s_box);
    PT_Splat(mo->x, mo->y, 64, YOURS, NULL);
    q->covered++;
}

// what chapter 06 asks: can this monster see that object?
boolean PT_Sees(mobj_t *a, mobj_t *b)
{
    if (ov_paint && b->player && b->player->mo == b && pt[b->player - players].dive
        && P_AproxDistance(a->x - b->x, a->y - b->y) >= 128 * FRACUNIT) return false;
    return P_CheckSight(a, b);
}

int PT_Speed(mobj_t *m)
{
    int s = m->info->speed;
    if (ov_paint && !(m->flags & MF_FLOAT) && PT_Square(m->x, m->y) == YOURS) { s >>= 1; if (s < 1) s = 1; }
    return s;
}

// after everything else in a tic
void PT_EndTic(void)
{
    int left_ = 0, icon = 0, i, leave = 0;
    if (!ov_paint) return;
    for (thinker_t *t = thinkercap.next; t != &thinkercap; t = t->next)
        if (t->function.acp1 == (actionf_p1) P_MobjThinker)
        {
            mobj_t *m = (mobj_t *) t;
            if (m->type == MT_BOSSBRAIN) icon = 1;
            if (PT_IsMonster(m) && !(m->flags & MF_SURRENDERED)) left_++;
        }
    if (!started || left_ || icon)
    {
        pt_countdown = -1;
        for (i = 0; i < MAXPLAYERS; i++) pt[i].holduse = 0;
        return;
    }
    if (pt_countdown == -1) { pt_countdown = 1050; return; }
    if (pt_countdown) pt_countdown--;
    for (i = 0; i < MAXPLAYERS; i++)
    {
        if (!playeringame[i]) continue;
        if (players[i].cmd.buttons & BT_USE) pt[i].holduse++; else pt[i].holduse = 0;
        if (pt[i].holduse >= 35) leave = 1;
    }
    if ((!pt_countdown || leave) && gameaction != ga_completed) G_ExitLevel();
}
