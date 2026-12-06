/* lieroBee's contract: the C interface every candidate implements (protected; the judge's harness is compiled with
   the tip's copy of this file, never a candidate's).

   The program is Liero 1.33 rebuilt: given Liero's own data files and the keys held at each step, it draws, step by
   step, exactly the screens the original draws. The charter (hive/charter.md, "The contract") says what a step is and
   how the reference frames were made; this file says only how the harness calls the program.

   Every external name of the program begins with liero_ (the judge's namespace). The program reads no file, no clock
   and no environment, and writes nothing: everything it needs comes through these calls. It calls nothing of the C
   library but memory and strings (memcpy, memmove, memset, memcmp, malloc, calloc, realloc, free, strlen, abort).

   One process plays every script, one game after the other, in an order that changes from one run to the next: a
   game keeps all its state in its struct liero_game, and leaves nothing behind (no static variable one game changes
   and the next reads), or the judge refuses the program: after playing every script, the harness plays them all
   again, last first, and each step must show the same screen as the first time. A program's memory is its own: it
   never reads or writes outside what it allocated and the buffers it is given. */

#ifndef LIERO_H
#define LIERO_H

#include <stddef.h>

#define LIERO_WIDTH 320
#define LIERO_HEIGHT 200
#define LIERO_PIXELS (LIERO_WIDTH * LIERO_HEIGHT) /* one byte per pixel, a palette index, row after row */
#define LIERO_PALETTE 768                         /* 256 colours x (red, green, blue), each 0..63 (VGA DAC) */
#define LIERO_KEYS 32                             /* 256 bits: the keys held, by PC keyboard scancode (below) */

/* A key is held during a step when bit (k & 7) of keys[k >> 3] is 1. For k below 128, k is the key's set-1 make
   code (1 = Escape, 28 = Enter, 19 = R, 29 = left Ctrl...); for k from 128, the key sends the prefix 0xE0 then the
   make code k - 128 (128 + 72 = the up arrow, 128 + 29 = right Ctrl...). Liero tells the two apart: the arrows and
   the keypad's 8, 4, 6, 2 are different keys to it. */

struct liero_file {
    const unsigned char *data; /* valid until liero_free */
    size_t size;
};

/* Liero's own files, given whole, as the original reads them from its folder, and the PC's clock. */
struct liero_data {
    long long start_time;       /* the clock when DOS started: seconds since 1 January 1970, 00:00 UTC; the PC's
                                   clock then runs with the emulated time (the charter, "The contract") */
    struct liero_file exe;      /* LIERO.EXE (its tables: weapons, sounds' names, texts...) */
    struct liero_file chr;      /* LIERO.CHR (graphics, fonts, palette) */
    struct liero_file names;    /* NAMES.DAT */
    struct liero_file settings; /* LIERO.DAT (the settings the original starts with) */
};

struct liero_game;

/* Starts the program, as the original starts from DOS with the command line the charter gives. NULL: nothing will be
   drawn (every step then counts as a frame missed). */
struct liero_game *liero_new(const struct liero_data *data);

/* One step: the keys held during it, and the screen. pixels and palette are the screen's memory: the same two buffers
   at every call of a game, keeping between calls what the program left there (all zero before the first step).
   Returns 1 (any value but 0) when the step shows a frame (the buffers then hold it), 0 when it shows none. */
int liero_step(struct liero_game *game, const unsigned char keys[LIERO_KEYS], unsigned char pixels[LIERO_PIXELS],
               unsigned char palette[LIERO_PALETTE]);

/* Ends the program; game may be NULL. */
void liero_free(struct liero_game *game);

#endif
