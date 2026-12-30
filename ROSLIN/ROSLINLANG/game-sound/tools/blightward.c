/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* blightward.c DIR: Blightward's sounds, made by its own sfx.c, into DIR.
 * The file is included, not linked, so that its static functions (shot,
 * kill, crash) and its voices can be called one by one. */
#include "sfx.c"
#include "wav.h"

static float out[48000 * 8 * 2];
static struct bw_sfx s;
static const char *dir;

static void fresh(void) { bw_sfx_init(&s, BW_SFX_RATE), memset(out, 0, sizeof out); }
static void save(const char *name, double seconds)
{
    const int frames = (int)(seconds * BW_SFX_RATE);
    bw_sfx_render(&s, out, frames);
    wav_write(dir, name, out, frames, 2);
}

int main(int argc, char **argv)
{
    if (argc != 2) return fprintf(stderr, "usage: blightward DIR\n"), 2;
    dir = argv[1];
    fresh(), shot(&s), save("bw-shot", 0.1);
    fresh(), kill(&s, 0), save("bw-kill", 0.7);
    /* the same two notes that kill() plays, one at a time */
    fresh(), play(&s, (struct note){W_NOISE, 9000, 1100, 0.55, 0.38, 0, 0, 1, 2, 4200, 300}), save("bw-kill-noise", 0.7);
    fresh(), play(&s, (struct note){W_SQUARE, 330, 52, 0.36, 0.12, 0, 0, 1, 1.5, 1400, 300}), save("bw-kill-square", 0.7);
    fresh(), crash(&s), save("bw-crash", 1.6);
    fresh(), scour(&s), save("bw-scour", 0.15);
    fresh(), land(&s), save("bw-land", 0.2);

    /* the shapes: a voice with no sweep, no filter and hardly any fall */
    static const char *const shape[] = {"sine", "square", "triangle", "saw", "noise"};
    for (int w = W_SINE; w <= W_NOISE; w++) {
        char name[32];
        snprintf(name, sizeof name, "bw-wave-%s", shape[w]);
        fresh(), play(&s, (struct note){w, w == W_NOISE ? 4000 : 400, 0, 1.0, 0.3, 0, 0, 1, 0.01, 0, 0, 0.5}), save(name, 0.5);
    }
    /* one noise, through three settings of the same filter */
    static const double cut[] = {0, 2000, 500};
    for (int i = 0; i < 3; i++) {
        char name[32];
        snprintf(name, sizeof name, "bw-filter-%d", (int)cut[i]);
        fresh(), play(&s, (struct note){W_NOISE, 47999, 0, 2.0, 0.3, 0, 0, 1, 0.01, cut[i], 0, 0.5}), save(name, 1.5);
    }
    /* the fall's three curves that the effects use most */
    static const double curve[] = {1, 1.6, 2};
    for (int i = 0; i < 3; i++) {
        char name[32];
        snprintf(name, sizeof name, "bw-curve-%d", (int)(curve[i] * 10));
        fresh(), play(&s, (struct note){W_SQUARE, 2000, 0, 0.5, 0.3, 0, 0, 20, curve[i], 0, 0, 0.5}), save(name, 0.5);
    }
    /* the Skiff's engine: a second of thrust, its speed rising, then none */
    struct bw_game *g = calloc(1, sizeof *g);
    g->mode = M_PLAY, g->alive = 1, g->fuel = BW_FUEL, g->thrusting = 1;
    fresh();
    for (int n = 0; n < 150; n++) {
        g->step = n, g->thrusting = n < 100, g->v.x = n < 100 ? 0.35 * n / 100 : 0.35;
        bw_sfx_listen(&s, g), bw_sfx_render(&s, out + n * 1600, 800);
    }
    wav_write(dir, "bw-engine", out, 150 * 800, 2);
    /* a shot from the left and one from the right, to see the panning */
    fresh(), kill(&s, -0.75), save("bw-kill-left", 0.7);
    /* how many sounds at once: thirty kills in a step, and the limit */
    fresh();
    for (int i = 0; i < 30; i++) kill(&s, 0);
    save("bw-crowd", 0.7);
    return 0;
}
