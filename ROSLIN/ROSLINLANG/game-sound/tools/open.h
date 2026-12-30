/* SPDX-License-Identifier: MIT OR Apache-2.0 */
/* open.h: what the three C++ games' renderers share. A game's sfx.cpp is
 * included after this, with its class opened, so that one bell or one
 * engine can be made without playing a whole game round it. */
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <string>
#include <vector>
#include "wav.h"
#define private public
#include "sfx.cpp"
#undef private

static const char *dir;
static std::vector<float> made;                 /* what has been rendered so far */
template <class S> static void more(S &s, double seconds)
{
    const size_t at = made.size(), n = (size_t)(seconds * 48000);
    made.resize(at + n * 2);
    s.render(&made[at], (int)n);
}
static void save(const char *name) { wav_write(dir, name, made.data(), (int)(made.size() / 2), 2), made.clear(); }
