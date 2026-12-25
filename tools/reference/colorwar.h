#ifndef PAINT_H
#define PAINT_H
#include "override.h"
#include "d_player.h"
#define YOURS 1
#define THEIRS 2
#define BT_DIVE 64
#define MF_SURRENDERED 0x10000000
typedef struct { int meter, points, dive, protect, covered, giveup, holduse, square; } paintplayer_t;
extern paintplayer_t pt[MAXPLAYERS];
extern int pt_countdown, pt_bulletradius, pt_spray, pt_cols, pt_rows, pt_inside;
extern unsigned char *pt_sq;
int PT_IsMonster(mobj_t *m);
int PT_Square(fixed_t x, fixed_t y);
int PT_Reach(fixed_t x, fixed_t y, fixed_t tx, fixed_t ty);
void PT_Splat(fixed_t x, fixed_t y, int radius, int side, player_t *who);
void PT_Level(void);
void PT_Reborn(player_t *p);
void PT_Player(player_t *p);
int PT_Push(player_t *p, int move);
int PT_Tank(player_t *p, int n);
int PT_Cost(player_t *p);
int PT_Enough(player_t *p);
void PT_LeaveBFG(player_t *p);
void PT_Blow(player_t *p, int radius);
void PT_Drips(mobj_t *mo, angle_t angle, fixed_t frac);
void PT_Trail(mobj_t *m);
void PT_Explode(mobj_t *m);
void PT_Barrel(mobj_t *m);
void PT_Surrender(mobj_t *t, mobj_t *inflictor, mobj_t *source);
void PT_Cover(player_t *p, mobj_t *source);
boolean PT_Sees(mobj_t *a, mobj_t *b);
int PT_Speed(mobj_t *m);
void PT_EndTic(void);
#endif
