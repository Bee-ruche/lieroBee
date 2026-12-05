/* SHA-256 (FIPS 180-4) for lieroBee's harness: one call, a whole buffer in, 32 bytes out. */
#ifndef LIEROBEE_SHA256_H
#define LIEROBEE_SHA256_H
#include <stddef.h>
void lierobee_sha256(const unsigned char *data, size_t size, unsigned char digest[32]);
#endif
