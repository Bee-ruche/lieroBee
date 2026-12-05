/* A worker's tool (never the judge's): plays one bundle (bee/check/bundle.py) to a step and writes the screen there,
   64,000 pixels then 768 palette bytes, or nothing when the step shows no frame. Built by bee/check/frames.py.
   usage: dump <bundle> <step> <out> */
#include "liero.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned long le(const unsigned char *p, int n)
{
    unsigned long v = 0;
    while (n--)
        v = v << 8 | p[n];
    return v;
}

int main(int argc, char **argv)
{
    static unsigned char screen[LIERO_PIXELS + LIERO_PALETTE];
    struct liero_file *files[4];
    struct liero_data data;
    struct liero_game *game;
    unsigned char *b;
    long size;
    unsigned long at = 16, steps, step, i;
    int k, shown = 0;
    FILE *f;
    if (argc != 4 || !(f = fopen(argv[1], "rb")))
        return 2;
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    rewind(f);
    b = malloc((size_t)size);
    if (!b || fread(b, 1, (size_t)size, f) != (size_t)size || memcmp(b, "LIEROBE1", 8) != 0)
        return 2;
    fclose(f);
    data.start_time = (long long)le(b + 8, 8);
    files[0] = &data.exe, files[1] = &data.chr, files[2] = &data.names, files[3] = &data.settings;
    for (k = 0; k < 4; k++) {
        files[k]->size = le(b + at, 4);
        files[k]->data = b + at + 4;
        at += 4 + files[k]->size;
    }
    steps = le(b + at, 4);
    at += 4;
    step = strtoul(argv[2], NULL, 10);
    if (step < 1 || step > steps)
        return 2;
    game = liero_new(&data);
    for (i = 0; game && i < step; i++) {
        unsigned char keys[LIERO_KEYS];
        memcpy(keys, b + at + i * LIERO_KEYS, LIERO_KEYS);
        shown = liero_step(game, keys, screen, screen + LIERO_PIXELS);
    }
    liero_free(game);
    if (!(f = fopen(argv[3], "wb")))
        return 2;
    if (shown && fwrite(screen, 1, sizeof(screen), f) != sizeof(screen))
        return 2;
    return fclose(f) != 0;
}
