/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* synths.c DIR: the six built-in synths, played by the music service's own synth/felucca.c, into DIR. Each note is
 * begun, held and let go as Synth_Note does, with a preset and then settings by the numbers Synth_FEParam uses. */
#include "synth.h"
#include "felucca.h"
#include "wav.h"

enum { RATE = 48000, ANALOG = 0, LOFI, TRIO, WHEEL, NOISE, PHASE, ATK = 8, DEC, SUS, REL };
static float out[RATE * 8 * 2];
static const char *dir;

struct set { int what, value; };

/* one note of a preset with n settings changed: held ms of it, all ms in the file */
static void note(const char *name, int part, int preset, const struct set *s, int n, int key, int vel, int held, int all)
{
    struct synth_engine *e = felucca_new(part);
    if (!e || preset >= felucca_preset_count(part)) { fprintf(stderr, "synths: %s\n", name); exit(1); }
    e->set_rate(e, RATE);
    felucca_preset_load(part, preset);
    for (int i = 0; i < n; i++) felucca_param_set(part, s[i].what, s[i].value);
    e->reset(e);
    memset(out, 0, sizeof out);
    e->note_on(e, 0, key, vel);
    e->render(e, out, held * RATE / 1000);
    e->note_off(e, 0, key);
    e->render(e, out + 2 * (held * RATE / 1000), (all - held) * RATE / 1000);
    for (int i = 0; i < 2 * all * RATE / 1000; i++) out[i] *= 0.5f;     /* room for the loudest, as Synth_Volume 128 */
    wav_write(dir, name, out, all * RATE / 1000, 2);
    e->destroy(e);
}
#define SET(...) (const struct set[]){__VA_ARGS__}, (int)(sizeof((const struct set[]){__VA_ARGS__}) / sizeof(struct set))
#define GATE {ATK, 0}, {DEC, 0}, {SUS, 127}, {REL, 0}

int main(int argc, char **argv)
{
    if (argc != 2) return fprintf(stderr, "usage: synths DIR\n"), 2;
    dir = argv[1];
    char name[40];

    /* one note, A of 220 Hz, on a preset of each: what the six sound like */
    static const struct { int part, preset, key; } six[] = {{ANALOG, 0, 57}, {LOFI, 4, 57}, {TRIO, 2, 57}, {WHEEL, 0, 57}, {NOISE, 3, 57}, {PHASE, 4, 57}};
    for (int i = 0; i < 6; i++) snprintf(name, sizeof name, "fe-six-%d", i), note(name, six[i].part, six[i].preset, NULL, 0, six[i].key, 127, 700, 1200);

    /* ANALOG: one saw, the filter at four places, with resonance (KTR is 0, so that CUT alone decides) */
    static const int cut[] = {30, 60, 90, 127};
    for (int i = 0; i < 4; i++) snprintf(name, sizeof name, "fe-cut-%d", cut[i]), note(name, ANALOG, 0, SET({2, 0}, {3, 0}, {4, cut[i]}, {5, 60}, {6, 0}, {7, 0}, GATE), 45, 127, 700, 700);

    /* the envelope's settings: attack, decay and release at five values */
    static const int t[] = {20, 40, 60, 80, 110};
    for (int i = 0; i < 5; i++) {
        snprintf(name, sizeof name, "fe-atk-%d", t[i]), note(name, ANALOG, 5, SET({2, 0}, {ATK, t[i]}, {DEC, 0}, {SUS, 127}, {REL, 0}), 69, 127, 2500, 2600);
        snprintf(name, sizeof name, "fe-dec-%d", t[i]), note(name, ANALOG, 5, SET({2, 0}, {ATK, 0}, {DEC, t[i]}, {SUS, 0}, {REL, 0}), 69, 127, 2500, 2600);
        snprintf(name, sizeof name, "fe-rel-%d", t[i]), note(name, ANALOG, 5, SET({2, 0}, {ATK, 0}, {DEC, 0}, {SUS, 127}, {REL, t[i]}), 69, 127, 200, 4000);
    }
    /* the same note, louder and softer: what velocity does */
    static const int vel[] = {1, 32, 64, 127};
    for (int i = 0; i < 4; i++) snprintf(name, sizeof name, "fe-vel-%d", vel[i]), note(name, ANALOG, 5, SET({2, 0}, GATE), 69, vel[i], 400, 500);

    /* LOFI: one triangle, in 8-bit steps and in 4-bit ones, a wave from its tables, and the kick of band.bas */
    note("fe-lofi-8bit", LOFI, 1, SET({0, 2}, {7, 127}, GATE), 45, 127, 300, 300);
    note("fe-lofi-4bit", LOFI, 1, SET({0, 0}, {7, 127}, GATE), 45, 127, 300, 300);
    note("fe-lofi-wram", LOFI, 1, SET({0, 0}, {1, 4}, {2, 92}, {7, 127}, GATE), 45, 127, 300, 300);
    note("fe-kick", LOFI, 1, SET({0, 2}, {4, 12}, {DEC, 38}, {SUS, 0}), 55, 127, 140, 400);

    /* TRIO: hard sync with the second oscillator 0, 7 and 19 semitones up */
    static const int up[] = {0, 7, 19};
    for (int i = 0; i < 3; i++) snprintf(name, sizeof name, "fe-sync-%d", up[i]), note(name, TRIO, 2, SET({1, up[i]}, {5, 127}, {6, 0}, GATE), 45, 127, 300, 300);
    /* ring modulation: the bell as its preset is, and with the third oscillator an octave up */
    note("fe-ring-18", TRIO, 3, NULL, 0, 69, 127, 700, 1500);
    note("fe-ring-12", TRIO, 3, SET({2, 12}), 69, 127, 700, 1500);

    /* WHEEL: a flute, reeds and every bar, with no click and no rotor */
    static const int reg[] = {0, 10, 15};
    for (int i = 0; i < 3; i++) snprintf(name, sizeof name, "fe-reg-%d", reg[i]), note(name, WHEEL, 0, SET({0, reg[i]}, {5, 0}, {6, 0}, {7, 0}, GATE), 57, 127, 700, 700);

    /* NOISE: its four sources, with the filter open; the register is clocked five octaves above the key */
    for (int m = 0; m < 4; m++) snprintf(name, sizeof name, "fe-noise-%d", m), note(name, NOISE, 0, SET({0, m}, {1, 0}, {2, 127}, {3, 0}, {4, 0}, {5, m == 1 ? 100 : 0}, {6, 0}, {7, m == 2 ? 60 : 0}, GATE), 57, 127, 500, 500);
    /* the snare and the hat of band.bas: one sound, two notes */
    note("fe-snare", NOISE, 0, SET({1, 0}, {2, 92}, {3, 66}, {4, 127}, {6, 0}, {ATK, 0}, {DEC, 40}, {SUS, 0}, {REL, 28}), 60, 95, 80, 400);
    note("fe-hat", NOISE, 0, SET({1, 0}, {2, 92}, {3, 66}, {4, 127}, {6, 0}, {ATK, 0}, {DEC, 40}, {SUS, 0}, {REL, 28}), 90, 60, 20, 400);

    /* PHASE: the bent saw at four amounts of DCW, ENV off */
    static const int dcw[] = {0, 40, 80, 127};
    for (int i = 0; i < 4; i++) snprintf(name, sizeof name, "fe-dcw-%d", dcw[i]), note(name, PHASE, 0, SET({2, dcw[i]}, {3, 0}, GATE), 45, 127, 500, 500);
    note("fe-reso", PHASE, 3, SET({2, 70}, {3, 0}, GATE), 45, 127, 500, 500);
    note("fe-brass", PHASE, 0, NULL, 0, 45, 127, 900, 1300);
    return 0;
}
