/* The judge's floor, not the game: a program that starts nothing and so draws no frame. Every frame of every script
   counts as missed until a candidate draws it. The first task replaces this file. */

#include "liero.h"

struct liero_game *liero_new(const struct liero_data *data)
{
    (void)data;
    return NULL;
}

int liero_step(struct liero_game *game, const unsigned char keys[LIERO_KEYS], unsigned char pixels[LIERO_PIXELS],
               unsigned char palette[LIERO_PALETTE])
{
    (void)game;
    (void)keys;
    (void)pixels;
    (void)palette;
    return 0;
}

void liero_free(struct liero_game *game)
{
    (void)game;
}
