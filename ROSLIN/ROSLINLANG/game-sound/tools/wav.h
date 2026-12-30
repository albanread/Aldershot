/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* wav.h: writes what a game's own sound code made to a WAV file, 16-bit at
 * 48 kHz, as the games' players do. Nothing is played. */
#ifndef BOOK_WAV_H
#define BOOK_WAV_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void wav_word(FILE *f, unsigned v, int n) { while (n--) fputc((int)(v & 255), f), v >>= 8; }

/* lr: frames of `channels` samples, where 1.0 is full scale */
static void wav_write(const char *dir, const char *name, const float *lr, int frames, int channels)
{
    char path[1024];
    snprintf(path, sizeof path, "%s/%s.wav", dir, name);
    FILE *f = fopen(path, "wb");
    if (!f) { perror(path); exit(1); }
    const unsigned bytes = (unsigned)(frames * channels * 2);
    fputs("RIFF", f), wav_word(f, 36 + bytes, 4), fputs("WAVEfmt ", f), wav_word(f, 16, 4), wav_word(f, 1, 2);
    wav_word(f, (unsigned)channels, 2), wav_word(f, 48000, 4), wav_word(f, 48000u * 2u * (unsigned)channels, 4);
    wav_word(f, 2u * (unsigned)channels, 2), wav_word(f, 16, 2), fputs("data", f), wav_word(f, bytes, 4);
    for (int i = 0; i < frames * channels; i++) {
        float v = lr[i] * 32767.0f;
        v = v > 32767.0f ? 32767.0f : v < -32768.0f ? -32768.0f : v;
        wav_word(f, (unsigned)(int)v & 0xffff, 2);
    }
    if (fclose(f)) { perror(path); exit(1); }
}
#endif
