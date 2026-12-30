# A crowd

!Daredown has a crowd in its stands. It cheers when a stunt succeeds and says "Oooh" when one fails. There is no recording of people in the game. This is the most elaborate sound in the collection, but every part of it has been met already.

## A voice

A voice has two parts. The throat makes a buzz, rich in harmonics. The mouth then acts as a filter. It strengthens a few bands of frequencies, called formants, and the ear uses their places to tell one vowel from another. This is general knowledge about speech, and the code follows it.

## Eighteen throats

From `apps/daredown/src/sfx.cpp`:

```cpp
for (int k = 0; k < 18; k++) {
    if ((i & 63) == 0) waver[k] += (white() * 0.05f - waver[k] * 0.02f);
    throat[k] += (150 + 23.f * (float)k + (k % 3 == 0 ? 160 : 0)) * pitch
        * (1 + waver[k]) / RATE;
    if (throat[k] >= 1) throat[k] -= 1;
    t += (1 - 2 * throat[k]) * (k & 1 ? 1.f : -1.f);
}
```

Each throat is a saw wave. Their pitches run from 173 to 655 Hz before the crowd's own pitch is applied. Every third is 160 Hz higher than its place in the row, so there are deep voices and high ones. `waver` makes each drift at random. Without it, 18 steady waves sound like an organ and not like people.

## A mouth

The total, with some noise for breath, goes through three band filters:

From `apps/daredown/src/sfx.cpp`:

```cpp
const float f1 = 560 - 130 * vowel, f2 = 1750 - 950 * vowel, f3 = 2700;
```

`vowel` is 0 for "yeay" and 1 for "oooh". The second formant moves most, from 1,750 Hz down to 800 Hz.

The two events set the vowel and the pitch:

From `apps/daredown/src/sfx.cpp`:

```cpp
/* "Oooh" */
case E_FAIL: joy.now = 0.75f, vowel_want = 1, vowel = 0.7f, pitch = 1.15f,
    pitch_want = 0.72f; break;
```

The pitch starts high and sinks, as it does when people are disappointed. For a success the vowel is 0, and the pitch goes up from 1.05 towards 1.35.

![The two reactions](../pictures/crowd.png)

In the upper picture there are two bands, near 430 and 800 Hz. In the lower one the second band is near 1,750 Hz, with a third above it. The bright horizontal lines are the horns, which play a tune at the same time.

## Hands

Clapping is made of single claps, each a voice with 12 ms of noise. In each sample there is a small chance that one starts:

From `apps/daredown/src/sfx.cpp`:

```cpp
puff(q, 1, 0.012f, 1300 + 500 * white(), 1);
```

Each clap has its own cutoff, level and place from left to right, all chosen at random. The chance falls as time passes, so the applause thins out.
