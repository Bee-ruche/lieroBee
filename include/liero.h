/* lieroBee's contract: the C interface every candidate implements (protected; the judge's harness is compiled with
   the tip's copy of this file, never a candidate's).

   The program is Liero 1.33 rebuilt: given Liero's own data files and the keys held at each step, it draws, step by
   step, exactly the screens the original draws. The charter (hive/charter.md, "The contract") says what a step is and
   how the reference frames were made; this file says only how the harness calls the program.

   Every external name of the program begins with liero_ (the judge's namespace). The program reads no file, no clock
   and no environment, and writes nothing: everything it needs comes through these calls. */

#ifndef LIERO_H
#define LIERO_H

#include <stddef.h>

#define LIERO_WIDTH 320
#define LIERO_HEIGHT 200
#define LIERO_PIXELS (LIERO_WIDTH * LIERO_HEIGHT) /* one byte per pixel, a palette index, row after row */
#define LIERO_PALETTE 768                         /* 256 colours x (red, green, blue), each 0..63 (VGA DAC) */
#define LIERO_KEYS 16                             /* 128 bits, one per PC keyboard scancode (set 1, make code) */

/* A key is held during a step when bit (k & 7) of keys[k >> 3] is 1, k being its scancode (1 = Escape, 28 = Enter,
   72 = up arrow...; extended keys as the charter says). */

struct liero_file {
    const unsigned char *data; /* valid until liero_free */
    size_t size;
};

/* Liero's own files, given whole, as the original reads them from its folder. */
struct liero_data {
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
   Returns 1 when the step shows a frame (the buffers then hold it), 0 when it shows none. */
int liero_step(struct liero_game *game, const unsigned char keys[LIERO_KEYS], unsigned char pixels[LIERO_PIXELS],
               unsigned char palette[LIERO_PALETTE]);

/* Ends the program; game may be NULL. */
void liero_free(struct liero_game *game);

#endif
