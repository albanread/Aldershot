/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* lamplighter.cpp DIR: Lamplighter's sounds, made by its own sfx.cpp, into DIR. */
#include "open.h"
using namespace lamp;

static std::unique_ptr<Game> fresh_game(int which)
{
    auto g = std::make_unique<Game>();
    memset((void *)g.get(), 0, sizeof(Game));
    g->which = which, g->mode = M_PLAY, g->step = 100;
    return g;
}
static void event(const char *name, int which, int what, int n, double force, double seconds)
{
    auto s = std::make_unique<Sound>();
    auto g = fresh_game(which);
    g->ev[0] = {what, 256, 400, force, n}, g->nev = 1;
    s->listen(*g), s->wind_want = 0, more(*s, seconds), save(name);
}

int main(int argc, char **argv)
{
    if (argc != 2) return fprintf(stderr, "usage: lamplighter DIR\n"), 2;
    dir = argv[1];
    event("ll-flipper", LAMPLIGHTER, E_FLIP_L, 0, 1, 0.3);
    event("ll-wood", LAMPLIGHTER, E_HIT, 0, 0.6, 0.3);
    event("ll-rubber", LAMPLIGHTER, E_RUBBER, 0, 0.6, 0.3);
    event("ll-metal", LAMPLIGHTER, E_METAL, 0, 0.6, 0.3);
    event("ll-lane", LAMPLIGHTER, E_LANE, 0, 1, 1.6);
    event("ll-jackpot", LAMPLIGHTER, E_JACKPOT, 0, 1, 2.4);
    /* one note of a chime bar and one of a bell, alone */
    auto s = std::make_unique<Sound>();
    s->bar(74, 256, 0.34f, 0, 1.0f), more(*s, 1.4), save("ll-bar");
    s = std::make_unique<Sound>(), s->bell(523, 256, 0.36f, 0, 0.8f), more(*s, 1.2), save("ll-bell");
    s = std::make_unique<Sound>(), s->thunderclap(0.62f), more(*s, 3.5), save("ll-thunder");
    s = std::make_unique<Sound>(), s->whistle(256, 0.42f, 0, 1.5f), more(*s, 1.6), save("ll-whistle");
    /* the street organ: its waltz, twice through its sixteen bars would be 28.8 s; the first time */
    s = std::make_unique<Sound>(), s->tune = 0, s->tune_at = 0, more(*s, 14.4), save("ll-waltz");
    /* Lightkeeper's surf by day, then the storm's wind */
    for (int night = 0; night < 2; night++) {
        s = std::make_unique<Sound>();
        auto g = fresh_game(LIGHTKEEPER);
        g->night = night, s->listen(*g), more(*s, 12), save(night ? "ll-wind" : "ll-surf");
    }
    /* a ball that rolls faster and faster */
    s = std::make_unique<Sound>();
    auto g = fresh_game(LAMPLIGHTER);
    g->ball[0].where = TABLE, g->ball[0].p = {256, 400};
    for (int n = 0; n < 180; n++) g->ball[0].v = {0, 1300.0 * n / 180}, s->listen(*g), more(*s, 1.0 / 60);
    save("ll-roll");
    return 0;
}
