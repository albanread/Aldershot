/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* chips.c DIR: the game pane's two chips, made by its own sound.c, chip.c and
 * abc.c, into DIR. This stands where apps/gamepane/pump.c does: it pulls 10 ms
 * at a time from the same filler, and writes a file and not soundd's ring. */
#include "sound.h"
#include "rosgd/platform.h"
#include "galaxigans_tunes.h"
#include "wav.h"

static ros_audio_fill_float *filler;
void ros_audio_add_float(ros_audio_fill_float *fn) { filler = fn; }
void ros_audio_remove_float(ros_audio_fill_float *fn) { if (filler == fn) filler = NULL; }
int ros_audio_bus_rate(void) { return 48000; }

static struct sound s;
static float out[48000 * 20 * 2];
static const char *dir;

static void start(void)
{
    memset(&s, 0, sizeof s), memset(out, 0, sizeof out);
    if (!sound_start(&s)) fprintf(stderr, "chips: %s\n", s.why), exit(1);
}
static void save(const char *name, double seconds)
{
    const int n = (int)(seconds * 100);
    for (int i = 0; i < n; i++) filler(out + i * 960, 480, 48000);
    wav_write(dir, name, out, n * 480, 2);
    sound_stop(&s);
}
static void effect(const char *name, int e, int param, double seconds) { start(), sound_sfx(&s, e, param), save(name, seconds); }
static void tune(const char *name, const char *abc, double seconds)
{
    start();
    const int t = sound_tune(&s, abc);
    if (t < 0) fprintf(stderr, "chips: %s: %s\n", name, s.why), exit(1);
    sound_music(&s, t, 0), save(name, seconds);
}

int main(int argc, char **argv)
{
    if (argc != 2) return fprintf(stderr, "usage: chips DIR\n"), 2;
    dir = argv[1];
    effect("gp-shot", SFX_SHOT, 0, 0.4), effect("gp-boom", SFX_BOOM, 0, 1.6), effect("gp-dive", SFX_DIVE, 0, 1.2);
    effect("gp-pickup", SFX_PICKUP, 0, 0.6), effect("gp-dies", SFX_PLAYER_DIES, 0, 5.0);
    effect("gp-pickup-500", SFX_PICKUP, 500, 0.6);
    effect("tw-jump", SFX_SHOT, -1200, 0.4), effect("tw-spring", SFX_SHOT, 500, 0.4);
    tune("gx-grunt", M_GRUNT, 3.0), tune("gx-moth", M_MOTH, 3.0);
    /* Gemsmith's run of three in Gemsmith.lua's own words */
    tune("gs-run1", "X:1\nT:Run 1\nM:4/4\nL:1/32\nQ:1/4=120\nK:C\nG2 B2 d4|]\n", 0.8);
    /* one note's envelope: a held pulse, gate off after half a second */
    static struct chip c;
    static float mono[48000 * 2];
    chip_init(&c), chip_set_wave(&c, 0, CHIP_PULSE), chip_set_pulse_width(&c, 0, 0x800), chip_set_freq_hz(&c, 0, 1000);
    chip_set_adsr(&c, 0, 6, 8, 8, 8), chip_gate_on(&c, 0), chip_render(&c, mono, 24000);
    chip_gate_off(&c, 0), chip_render(&c, mono + 24000, 48000), wav_write(dir, "gp-adsr", mono, 72000, 1);
    return 0;
}
