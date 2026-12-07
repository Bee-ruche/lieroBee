/* The known failure (.github/workflows/judge-check.yml): laid over the tip, this liero.c reads memory at an address
 * that is no address, the data file's size, at the first call, so the program crashes: the judge must refuse it. */
#include "liero.h"

struct liero_game *liero_new(const struct liero_data *d)
{
    return (struct liero_game *)(unsigned long)*(volatile const unsigned char *)(unsigned long)d->exe.size;
}

int liero_step(struct liero_game *g, const unsigned char k[LIERO_KEYS], unsigned char p[LIERO_PIXELS], unsigned char c[LIERO_PALETTE])
{
    (void)g; (void)k; (void)p; (void)c;
    return 0;
}

void liero_free(struct liero_game *g)
{
    (void)g;
}
