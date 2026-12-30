/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* puttlewick.cpp DIR: Puttlewick's sounds, made by its own sfx.cpp, into DIR. */
#include "open.h"
using namespace putt;

static Game fresh_game()
{
    static std::vector<Hole> hole(1);
    hole[0].par = 3;
    Game g{};
    g.course = &hole, g.strokes = 2, g.step = 100, g.mode = M_AIM, g.ball.track = -1;
    return g;
}
static void event(const char *name, int what, double force, double seconds, double x = SCENE_W / 2)
{
    auto s = std::make_unique<Sound>();
    Game g = fresh_game();
    g.ev.add(what, {x, 400}, force);
    s->listen(g), more(*s, seconds), save(name);
}

int main(int argc, char **argv)
{
    if (argc != 2) return fprintf(stderr, "usage: puttlewick DIR\n"), 2;
    dir = argv[1];
    event("pw-putt", E_PUTT, 0.5, 0.25);
    event("pw-putt-soft", E_PUTT, 0.05, 0.25);
    event("pw-cushion", E_CUSHION, 0.5, 0.25);
    event("pw-stone", E_STONE, 0.5, 0.25);
    event("pw-bar", E_BAR, 0.5, 0.35);
    event("pw-splash", E_SPLASH, 1, 1.2);
    event("pw-holed", E_HOLED, 1, 2.0);
    event("pw-brook", E_BROOK, 1, 0.5);
    event("pw-left", E_CUSHION, 1, 0.25, 0);
    /* the putt's four notes, one at a time, with neither the puff nor the echo */
    static const float f[4] = {940, 2310, 4150, 310}, l[4] = {0.55f, 0.35f, 0.16f, 0.35f}, t[4] = {0.045f, 0.028f, 0.016f, 0.05f};
    for (int k = 0; k < 4; k++) {
        auto s = std::make_unique<Sound>();
        s->mode(s->fresh(SCENE_W / 2, 0.575f), f[k], l[k], t[k]);
        more(*s, 0.06), save(("pw-mode-" + std::to_string((int)f[k])).c_str());
    }
    /* the ball rolling, slower and slower */
    auto s = std::make_unique<Sound>();
    Game g = fresh_game();
    g.mode = M_ROLL, g.ball.p = {640, 400};
    for (int n = 0; n < 180; n++) g.ball.v = {600.0 * (1 - n / 180.0), 0}, s->listen(g), more(*s, 1.0 / 60);
    save("pw-roll");
    return 0;
}
