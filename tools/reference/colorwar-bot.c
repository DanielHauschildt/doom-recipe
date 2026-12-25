// A player that plays the variant Paint by itself, to make recordings (GPLv2). Not part of any build's input.
// DOOM_BOT=<file to write> [DOOM_BOT_GIVEUP=<tic>] with a -timedemo of an empty recording; see make-recordings.sh.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "doomdef.h"
#include "doomstat.h"
#include "d_player.h"
#include "p_local.h"
#include "r_state.h"
#include "r_main.h"
#include "m_bbox.h"
#include "d_event.h"
#include "colorwar.h"

static FILE *out; static int on = -1, giveup = -1, T;
static unsigned rnd = 12345;
static int R(int n) { rnd = rnd * 1103515245u + 12345u; return (rnd >> 16) % n; }
static int gc, gr, ox, oy, lv = -1; static unsigned char *wall; static int *dist, *from, *queue;
static int path[4096], npath, stuck, wander, diving, strafe = 1, wepwait, seen_level;
static fixed_t lastx, lasty;
static int spend, shots[9], clears, storms; static int st_dive, st_levels, st_tics;

static int isdoor(int s) { switch (s) { case 1: case 26: case 27: case 28: case 31: case 32: case 33: case 34: case 117: case 118: return 1; } return 0; }
static int isexit(int s) { return s == 11 || s == 51 || s == 52 || s == 124; }
static sector_t *sec(int i) { return R_PointInSubsector(((i % gc + ox) * 16 + 8) << 16, ((i / gc + oy) * 16 + 8) << 16)->sector; }

static void grid(void)
{
    int key = gameepisode * 100 + gamemap;
    if (seen_level == key && leveltime > 1) return;
    seen_level = key; T = leveltime;
    int x0 = 1 << 30, x1 = -x0, y0 = x0, y1 = -x0;
    for (int i = 0; i < numvertexes; i++)
    { int x = vertexes[i].x >> 20, y = vertexes[i].y >> 20; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    ox = x0; oy = y0; gc = x1 - x0 + 1; gr = y1 - y0 + 1; int n = gc * gr;
    free(wall); free(dist); free(from); free(queue);
    wall = calloc(n, 1); dist = malloc(4 * n); from = malloc(4 * n); queue = malloc(4 * n);
    for (int i = 0; i < numlines; i++)
    {
        line_t *l = &lines[i];
        if (l->backsector && !(l->flags & ML_BLOCKING)) continue;
        for (int r = (l->bbox[BOXBOTTOM] >> 20) - oy - 1; r <= (l->bbox[BOXTOP] >> 20) - oy + 1; r++)
            for (int c = (l->bbox[BOXLEFT] >> 20) - ox - 1; c <= (l->bbox[BOXRIGHT] >> 20) - ox + 1; c++)
            {
                if (r < 0 || c < 0 || r >= gr || c >= gc) continue;
                fixed_t x = ((c + ox) * 16 + 8) << 16, y = ((r + oy) * 16 + 8) << 16, b[4], q = 15 * FRACUNIT;
                b[BOXTOP] = y + q; b[BOXBOTTOM] = y - q; b[BOXLEFT] = x - q; b[BOXRIGHT] = x + q;
                if (b[BOXRIGHT] <= l->bbox[BOXLEFT] || b[BOXLEFT] >= l->bbox[BOXRIGHT] || b[BOXTOP] <= l->bbox[BOXBOTTOM] || b[BOXBOTTOM] >= l->bbox[BOXTOP]) continue;
                if (P_BoxOnLineSide(b, l) == -1) wall[r * gc + c] = 1;
            }
    }
    npath = 0;
}
static int cell(fixed_t x, fixed_t y) { int c = (x >> 20) - ox, r = (y >> 20) - oy; return c < 0 || r < 0 || c >= gc || r >= gr ? -1 : r * gc + c; }

static int step(sector_t *a, sector_t *b)
{
    if (a == b) return 1;
    if (b->floorheight - a->floorheight > 24 * FRACUNIT) return 0;
    fixed_t f = a->floorheight > b->floorheight ? a->floorheight : b->floorheight;
    if (b->ceilingheight - f >= 56 * FRACUNIT) return 1;
    for (int i = 0; i < b->linecount; i++) if (isdoor(b->lines[i]->special)) return 1;
    return 0;
}

static void search(player_t *p)
{
    static const int dx[8] = {1,-1,0,0,1,1,-1,-1}, dy[8] = {0,0,1,-1,1,-1,1,-1};
    int n = gc * gr, h = 0, t = 0, s = cell(p->mo->x, p->mo->y), best = -1; npath = 0;
    unsigned char *goal = calloc(n, 1); int any = 0;
    if (s < 0) { free(goal); return; }
    for (thinker_t *k = thinkercap.next; k != &thinkercap; k = k->next)
    {
        if (k->function.acp1 != (actionf_p1) P_MobjThinker) continue;
        mobj_t *m = (mobj_t *) k; int c = cell(m->x, m->y), g = 0;
        if (c < 0) continue;
        if (PT_IsMonster(m) && !(m->flags & MF_SURRENDERED)) g = 1;
        if (m->flags & MF_SPECIAL) switch (m->sprite)
        {
          case SPR_SHOT: g = !p->weaponowned[wp_shotgun]; break; case SPR_MGUN: g = !p->weaponowned[wp_chaingun]; break;
          case SPR_SGN2: g = !p->weaponowned[wp_supershotgun]; break; case SPR_LAUN: g = !p->weaponowned[wp_missile]; break;
          case SPR_PLAS: g = !p->weaponowned[wp_plasma]; break; case SPR_CSAW: g = !p->weaponowned[wp_chainsaw]; break;
          case SPR_BPAK: case SPR_PSTR: case SPR_BFUG: case SPR_BKEY: case SPR_YKEY: case SPR_RKEY: case SPR_BSKU: case SPR_YSKU: case SPR_RSKU: g = 1; break;
          default: break;
        }
        if (g) { goal[c] = 1; any = 1; }
    }
    for (int i = 0; i < n; i++) dist[i] = -1;
    dist[s] = 0; from[s] = -1; queue[t++] = s;
    while (h < t)
    {
        int c = queue[h++]; sector_t *a = sec(c);
        if (goal[c] && c != s) { best = c; break; }
        for (int k = 0; k < 8; k++)
        {
            int x = c % gc + dx[k], y = c / gc + dy[k], d = y * gc + x;
            if (x < 0 || y < 0 || x >= gc || y >= gr || dist[d] >= 0 || (wall[d] && !goal[d])) continue;
            if (k > 3 && (wall[c / gc * gc + x] || wall[y * gc + c % gc])) continue;
            if (!step(a, sec(d))) continue;
            dist[d] = dist[c] + 1; from[d] = c; queue[t++] = d;
        }
    }
    if (wander > 0 || best < 0) { best = queue[t > 1 ? 1 + R(t - 1) : 0]; }
    if (best < 0 && !any) best = s;
    static int rev[65536]; int m = 0;
    for (int c = best; c >= 0 && m < 65536; c = from[c]) rev[m++] = c;
    for (int i = m - 1; i >= 0 && npath < 4096; i--) path[npath++] = rev[i];
    free(goal);
}

static void play(ticcmd_t *c, player_t *p)
{
    mobj_t *mo = p->mo, *aim = NULL; fixed_t bd = 1200 * FRACUNIT;
    grid();
    for (thinker_t *k = thinkercap.next; k != &thinkercap; k = k->next)
    {
        if (k->function.acp1 != (actionf_p1) P_MobjThinker) continue;
        mobj_t *m = (mobj_t *) k; fixed_t d;
        if (!(PT_IsMonster(m) || m->type == MT_BOSSBRAIN) || !(m->flags & MF_SHOOTABLE)) continue;
        d = P_AproxDistance(m->x - mo->x, m->y - mo->y);
        if (d < bd && P_CheckSight(mo, m)) { bd = d; aim = m; }
    }
    if (P_AproxDistance(mo->x - lastx, mo->y - lasty) < 64 * FRACUNIT) stuck++; else { stuck = 0; lastx = mo->x; lasty = mo->y; }
    if (stuck > 250) { wander = 200; stuck = 0; }
    if (wander) wander--;
    if (!npath || leveltime % 35 == 0) search(p);
    // where to go: some squares ahead on the path
    int me = cell(mo->x, mo->y), k = 0, b = 0; double bx = 1e9;
    for (int i = 0; i < npath && i < 40; i++)
    { double x = ((path[i] % gc + ox) * 16 + 8) - mo->x / 65536.0, y = ((path[i] / gc + oy) * 16 + 8) - mo->y / 65536.0, d = x * x + y * y; if (d < bx) { bx = d; k = i; } }
    (void) me;
    k += 2; if (k >= npath) k = npath - 1;
    angle_t want = mo->angle; int go = 0;
    if (npath > 1) { want = R_PointToAngle2(mo->x, mo->y, ((path[k] % gc + ox) * 16 + 8) << 16, ((path[k] / gc + oy) * 16 + 8) << 16); go = 1; }
    angle_t face = aim ? R_PointToAngle2(mo->x, mo->y, aim->x, aim->y) : want;
    int door = 0;
    if (npath > 1) for (int i = 1; i <= 4 && k - 2 + i < npath; i++) { sector_t *s = sec(path[k - 2 + i < 0 ? 0 : k - 2 + i]); if (s->ceilingheight - s->floorheight < 56 * FRACUNIT) door = 1; }
    int turn = (int)(face - mo->angle) / 65536, lim = aim ? 2560 : 1536;
    if (turn > lim) turn = lim; if (turn < -lim) turn = -lim;
    turn = (turn + 128) & ~255; c->angleturn = turn;
    angle_t rel = want - (mo->angle + ((unsigned) turn << 16)); int f = rel >> ANGLETOFINESHIFT;
    if (go) { c->forwardmove = FixedMul(50, finecosine[f]); c->sidemove = -FixedMul(40, finesine[f]); }
    if (aim && bd < 500 * FRACUNIT && !wander)
    {
        if (leveltime % 40 == 0 && R(2)) strafe = -strafe;
        c->sidemove = 40 * strafe; c->forwardmove = p->readyweapon == wp_chainsaw || p->readyweapon == wp_fist ? 50 : bd < 200 * FRACUNIT ? -25 : 10;
    }
    int off = abs((int)(face - mo->angle)) >> 16;
    int low = p->ammo[am_clip] < (spend ? 3 : 40);
    { static int was; if (p->mo->state == &states[S_PLAY_ATK1] && !was) { shots[p->readyweapon]++; storms += p->readyweapon == wp_bfg; } was = p->mo->state == &states[S_PLAY_ATK1]; }
    if (pt_countdown == 1049) clears++;
    if (aim && off < 2000 && !diving) b |= BT_ATTACK;
    if (!aim && !low && !diving && leveltime % 90 < (spend ? 75 : 12)) b |= BT_ATTACK;          // a trail to dive in
    if (p->readyweapon == wp_missile && (leveltime & 3) == 0) b &= ~BT_ATTACK;   // let go, so it fires again
    if (diving) diving--;
    else if (PT_Square(mo->x, mo->y) == YOURS && ((low && R(4) == 0) || (p->health < 60 && R(10) == 0) || (!aim && R(60) == 0))) diving = 30 + R(60);
    if (diving) { b |= BT_DIVE; b &= ~BT_ATTACK; st_dive++; }
    if (door && leveltime % 8 == 0) b |= BT_USE;
    if (spend && pt_countdown > 0 && pt_countdown < 700) b |= BT_USE;
    if (giveup >= 0 && st_tics >= giveup && st_tics < giveup + 75) b |= BT_USE | BT_DIVE;
    if (!wepwait-- )
    {
        int o[16], n = 0;
        for (int w = 0; w < 8; w++) if (p->weaponowned[w] && (w != wp_bfg || pt[0].meter >= 100) && !(w == wp_fist && R(3))) o[n++] = w;
        if (p->weaponowned[wp_supershotgun]) o[n++] = 2;
        int w = pt[0].meter >= 100 && gamemode != shareware ? wp_bfg : o[R(n)];
        if (!(b & BT_USE)) b |= BT_CHANGE | (w << BT_WEAPONSHIFT);
        wepwait = 100 + R(250);
    }
    c->buttons = b;
}

void BOT_Cmd(ticcmd_t *c)
{
    if (on < 0)
    {
        const char *f = getenv("DOOM_BOT"), *g = getenv("DOOM_BOT_GIVEUP"); on = f != NULL;
        if (on) { out = fopen(f, "wb"); if (g) giveup = atoi(g); if (getenv("DOOM_BOT_SEED")) rnd = atoi(getenv("DOOM_BOT_SEED")); wepwait = 60; spend = rnd % 2; }
    }
    if (!on) return;
    static int last = -1; int s = 0;
    memset(c, 0, sizeof *c);
    if (gamestate == GS_LEVEL && players[0].mo) play(c, &players[0]);
    else c->buttons = (T++ / 4) & 1 ? BT_USE : 0;
    c->angleturn &= ~255;
    unsigned char o[4] = { c->forwardmove, c->sidemove, (c->angleturn >> 8) & 255, c->buttons };
    fwrite(o, 1, 4, out); fflush(out);
    if (gamestate != last) { if (last == GS_LEVEL) st_levels++; last = gamestate; }
    if (++st_tics % 700 == 0 && gamestate == GS_LEVEL)
    {
        int l = 0;
        for (thinker_t *k = thinkercap.next; k != &thinkercap; k = k->next)
            if (k->function.acp1 == (actionf_p1) P_MobjThinker) { mobj_t *m = (mobj_t *) k; if (PT_IsMonster(m)) { if (m->flags & MF_SURRENDERED) s++; else l++; } }
        int y = 0; for (int i = 0; i < pt_cols * pt_rows; i++) y += pt_sq[i] == 1;
        fprintf(stderr, "bot %6d E%dM%d sur %d left %d share %d%% tank %d health %d meter %d covered %d dived %d clears %d shots %d %d %d %d %d %d %d %d %d\n", st_tics, gameepisode, gamemap,
                s, l, y * 100 / pt_inside, players[0].ammo[0], players[0].health, pt[0].meter, pt[0].covered, st_dive, clears, shots[0], shots[1], shots[2], shots[3], shots[4], shots[5], shots[6], shots[7], shots[8]);
    }
}
