/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* daredown.cpp DIR: Daredown's sounds, made by its own sfx.cpp, into DIR. */
#include "open.h"
using namespace dare;

static Course course;
static Run car() { Run r; r.c = &course, r.state = ST_GO; return r; }
static void event(const char *name, int what, double force, double seconds)
{
    auto s = std::make_unique<Sound>();
    Run r = car();
    r.ev.push_back({what, force, {}});
    s->hear(r, 0, false), s->still();           /* the event alone: no engine, no crowd's murmur */
    more(*s, seconds), save(name);
}

int main(int argc, char **argv)
{
    if (argc != 2) return fprintf(stderr, "usage: daredown DIR\n"), 2;
    dir = argv[1];
    /* the engine alone: two seconds idling, four rising on full gas, two with the gas let go */
    auto s = std::make_unique<Sound>();
    Run r = car();
    for (int n = 0; n < 480; n++) {
        const double t = n / 60.0;
        r.car.gas = t >= 2 && t < 6 ? 1 : 0;
        r.car.rpm = t < 2 ? 0 : t < 6 ? (t - 2) / 4 : std::max(0.0, 1 - (t - 6) / 1.6);
        s->hear(r, 0, false), s->crowd.want = 0, s->crowd.now = 0;
        more(*s, 1.0 / 60);
    }
    save("dd-engine");
    /* the engine held at one speed, off the gas and on it */
    for (int gas = 0; gas < 2; gas++) {
        s = std::make_unique<Sound>(), r = car(), r.car.rpm = (3000 - 850) / 6300.0, r.car.gas = gas;
        for (int n = 0; n < 180; n++) s->hear(r, 0, false), s->crowd.want = s->crowd.now = 0, more(*s, 1.0 / 60);
        save(gas ? "dd-engine-pull" : "dd-engine-ease");
    }
    /* tyres: the skid's level and pitch as hear() sets them for a hard slide at 20 m/s; no engine */
    s = std::make_unique<Sound>();
    s->skid.want = 0.22f, s->skid_f = 760 + 14 * 20, more(*s, 0.6), s->skid.want = 0, more(*s, 0.4), save("dd-skid");
    /* wind, at rest and then at 45 m/s */
    s = std::make_unique<Sound>(), r = car();
    for (int n = 0; n < 240; n++) {
        r.car.v = {0, 0, 45.0 * std::min(1.0, n / 200.0)}, s->hear(r, 0, false);
        s->engine.want = s->crowd.want = 0, more(*s, 1.0 / 60);
    }
    save("dd-wind");
    event("dd-knock", E_KNOCK, 1, 0.5);
    event("dd-hoop", E_HOOP, 1, 0.9);
    event("dd-splash", E_SPLASH, 1, 1.6);
    event("dd-goal", E_GOAL, 1, 1.5);
    event("dd-fail", E_FAIL, 1, 2.0);
    event("dd-win", E_WIN, 1, 4.0);
    return 0;
}
