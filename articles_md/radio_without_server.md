---
title: A radio station without a server
description: How a static website makes everyone hear the same song at the same moment, using nothing but the clock.
date: 2026-12-28
toc: true
---

![[Éthiopiques Radio](https://etiopix.github.io)](../res/products/ethiopiques/tn.webp)

I wanted a radio station for [Éthiopiques](https://ethiopiquesseries.bandcamp.com), the long series of Ethiopian music reissues. Not a playlist with a play button, but a radio: you open the page and something is already playing, and whoever else opens it hears the same thing.

The catch is that the site lives on GitHub Pages. There is no server of mine to keep time, pick songs or stream anything. It only hands out files.

It turns out you don't need one. **The clock can be the radio station.**

## The trick

A radio broadcast is really just an agreement about what is playing at each moment. A server usually makes that decision and tells everyone. But if every browser can work out the same answer by itself, nobody has to tell them anything.

All each browser needs is:

1. the same list of songs, with their lengths
2. the same way of ordering them
3. the current time

The first is a file, the second is code, and every device already has the third.

## Making the song list

A web page can't look inside a folder on a server, so a small Python script does it before I upload. It reads the tags from each audio file and writes `playlist.js`:

```js
window.PLAYLIST = [
    {
        "src": "songs/tezeta.mp3",
        "title": "Tezeta",
        "artist": "Mulatu Astatke",
        "album": "Éthiopiques 4",
        "duration": 372.4,
        "cover": "covers/3f9a0c.jpg"
    }
];
```

The duration matters most. It lets the browser lay out the whole schedule without downloading a single song.

## A shuffle everyone agrees on

A radio should feel shuffled, but `Math.random()` gives every visitor a different order. What I need is randomness that can be repeated: a *seeded* generator. Give it the same number and it produces the same sequence, on any device.

```js
function random(seed) {
    return () => {
        seed = (seed + 0x6d2b79f5) | 0;
        let value = Math.imul(seed ^ (seed >>> 15), 1 | seed);
        value = (value + Math.imul(value ^ (value >>> 7), 61 | value)) ^ value;
        return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
    };
}
```

This one is known as mulberry32.^[You don't need to follow the bit twiddling. All that matters is that it takes a seed, and that the same seed always gives the same numbers.] Plug it into an ordinary Fisher–Yates shuffle and `shuffle(songs, 42)` returns the same order for everybody.

## What's on right now?

Picture all the songs laid end to end. One full pass is a *cycle*. Cycles have been repeating since 1 January 1970, the moment computers count time from.^[The station has technically been on air for decades. It just had no listeners.]

To find the current song:

- divide the time by the cycle length to get the cycle number
- shuffle the songs using that number as the seed
- walk through the list, subtracting durations, until the remainder lands inside a song

```js
function locate(time) {
    const cycle = Math.floor(time / cycleLength);
    const order = shuffle(songs, cycle);
    let offset = time - cycle * cycleLength;
    let index = 0;
    while (index < order.length - 1 && offset >= order[index].duration) {
        offset -= order[index].duration;
        index++;
    }
    const next = order[index + 1] || shuffle(songs, cycle + 1)[0];
    return { song: order[index], offset, next };
}
```

This is the heart of the site. It answers "which song, and how far into it?" for any moment. Each cycle gets a new order, and every song plays once before the order changes.

Tuning in is then short: ask `locate` about now, load that song, and jump to `offset`. When the song ends, ask again.

## History for free

Because `locate` works for *any* moment, it also works for the past. To list what played earlier, step back to just before the current song started, ask what was on, step back to before *that* one started, and repeat.

Nothing is saved anywhere. A first-time visitor can see the last twenty songs, including ones that "played" while nobody was listening.

## The browser says no

Most browsers won't let a page make sound until you've interacted with it. A radio that waits politely at 0:00 isn't much of a radio.

So when sound is blocked, the station carries on muted. The timeline moves, songs change, and a small "Tap anywhere for sound" appears. When you tap, you join wherever the station has got to.

One detail caught me out. Jumping to the right position *before* playback had started was sometimes ignored, and the song began again from the top. Starting playback first and seeking afterwards fixed it.

## Real devices are messy

The idea is tidy. The rest of the work was dealing with everything that isn't.

**Lengths are never exact.** A file can end a fraction before the schedule says it should. Asking "what's on?" at that instant returns the song that just finished. If it has under two seconds left, the player skips ahead to the next one.

**Headphones have buttons.** Earbuds, lock screens and keyboards can pause and scrub audio. A radio can't stop anyone pausing, but it can ignore seeking, and jump back to the live position when play is pressed again.

**Loading takes time.** Only the current song is downloaded. In its last thirty seconds, the next one starts loading in the background.

## The time I was too clever

My first version didn't trust the visitor's clock. It asked the web server for the time and corrected the difference, using the response headers.

Soon, reloading the page could rewind the station by several songs, and two computers side by side disagreed by about thirty seconds. My best explanation is that GitHub Pages serves cached copies, and my code added the age of the cache on top of the server's date.^[I never proved this. I removed the correction and went back to the device's own clock.]

The lesson: most devices already set their clocks automatically, and they're good enough. My fix for a rare problem had likely created a common one.

## What it can't do

- **It isn't perfectly in sync.** Expect a few seconds between devices, more on a slow connection. You'd only notice with two of them in one room.
- **A wrong clock means a different station.** Someone whose clock is off hears a different part of the schedule.
- **Changing the songs rewrites time.** Add one track and the cycle length changes, so the whole schedule moves, past included.
- **There's no live anything.** No DJ, no listener count, no interrupting for an announcement. Those need a real server.

## Why I like it

The whole station is a few static files. There's nothing to restart and no database to back up, and ten listeners ask nothing more of my code than one does.^[The host still has bandwidth limits, and the music still has owners. A clever schedule solves neither.]

And the idea travels. Anything that should be the same for everyone at a given moment, such as a daily puzzle, a rotating quote or a shared countdown, can be built the same way: take the time, seed something with it, and let every browser reach the same answer on its own.

- Visit the site here - [etiopix.github.io](https://etiopix.github.io)
- Source code on [github](https://github.com/etiopix/etiopix.github.io)
