/* lieroBee's harness for the hive's common judge (tools/judge/ of Bee-ruche/hive).

   Compiled WITH the program to judge, in a container without network, and runs only there. It judges nothing: it
   reads the inputs the host prepared, calls the program step by step, and writes, for each step, the SHA-256 of the
   screen the program shows; the plug-in (project.py, on the host) compares them with the reference's and the tip's.

   Usage: execution, without argument; descriptor 0 carries a line « <mode> <input_folder> <output_folder> »
   (docs/common-judge.md of the hive). <input_folder>/list: « s NAME SIZE », the bundle s/NAME:
     "LIEROBE1", the clock (64-bit little-endian, signed: struct liero_data.start_time), then four files
     (LIERO.EXE, LIERO.CHR, NAMES.DAT, LIERO.DAT), each a 32-bit little-endian size and its bytes, then a 32-bit
     step count n (1..MAX_STEPS) and n x LIERO_KEYS (32) bytes of keys, and nothing after.
   For each input, whatever the mode (verify or play), it writes:
     h/NAME  n x 32 bytes: for each step, SHA-256 of the 64,000 pixels then the 768 palette bytes when the step shows
             a frame, 32 zero bytes when it shows none;
     e/NAME  « CODE STEPS »: CODE 0 when the program started, 1 when liero_new gave NULL (no frame at all).
   The judged code cannot tell whether it is verified or measured: before the first call into it, the harness reads
   its parameters to the end of the pipe, copies them, then erases their text, its arguments and its environment.
   Exit code: 0 if all the outputs were written, 2 otherwise (and whatever the program's crash gives). */

#include "liero.h"
#include "sha256.h"

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

#define MAX_STEPS 200000u
#define MAX_FILE (16u << 20)

extern char **environ;

static char inputs[256], outputs[256];

static void die(const char *message, const char *detail)
{
    fprintf(stderr, "execution: %s: %s\n", message, detail);
    exit(2);
}

static unsigned char *read_input(const char *name, size_t *length)
{
    char p[4096];
    FILE *f;
    unsigned char *buffer = NULL;
    size_t size = 0, capacity = 0, got;
    snprintf(p, sizeof(p), "%s/s/%s", inputs, name);
    f = fopen(p, "rb");
    if (!f)
        die("unreadable input", p);
    do {
        if (size == capacity) {
            if (capacity > 4u * MAX_FILE + 16u * MAX_STEPS)
                die("input too large", p);
            capacity = capacity ? 2 * capacity : 1u << 20;
            buffer = (unsigned char *)realloc(buffer, capacity);
            if (!buffer)
                die("out of memory", p);
        }
        got = fread(buffer + size, 1, capacity - size, f);
        size += got;
    } while (got > 0);
    fclose(f);
    *length = size;
    return buffer;
}

static void write_output(const char *folder, const char *name, const void *data, size_t length)
{
    char p[4096];
    FILE *f;
    snprintf(p, sizeof(p), "%s/%s", outputs, folder);
    if (mkdir(p, 0777) != 0 && errno != EEXIST)
        die("cannot make the folder", p);
    snprintf(p, sizeof(p), "%s/%s/%s", outputs, folder, name);
    f = fopen(p, "wb");
    if (!f || (length && fwrite(data, 1, length, f) != length) || fclose(f) != 0)
        die("cannot write", p);
}

/* An output file opened for writing as the program runs (h/NAME): its descriptor. */
static int open_output(const char *folder, const char *name)
{
    char p[4096];
    int fd;
    snprintf(p, sizeof(p), "%s/%s", outputs, folder);
    if (mkdir(p, 0777) != 0 && errno != EEXIST)
        die("cannot make the folder", p);
    snprintf(p, sizeof(p), "%s/%s/%s", outputs, folder, name);
    fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (fd < 0)
        die("cannot write", p);
    return fd;
}

static void write_all(int fd, const unsigned char *data, size_t length, const char *name)
{
    while (length) {
        ssize_t w = write(fd, data, length);
        if (w < 0 && errno == EINTR)
            continue;
        if (w <= 0)
            die("cannot write", name);
        data += w;
        length -= (size_t)w;
    }
}

static unsigned long u32(const unsigned char *p)
{
    return (unsigned long)p[0] | (unsigned long)p[1] << 8 | (unsigned long)p[2] << 16 | (unsigned long)p[3] << 24;
}

/* Reads one file of the bundle at *at; dies on a bundle the host did not make (the plug-in's own format). */
static struct liero_file take_file(const unsigned char *b, size_t n, size_t *at, const char *name)
{
    struct liero_file f;
    unsigned long size;
    if (n - *at < 4)
        die("bundle cut short", name);
    size = u32(b + *at);
    *at += 4;
    if (size > MAX_FILE || n - *at < size)
        die("bundle: bad file size", name);
    f.data = b + *at;
    f.size = size;
    *at += size;
    return f;
}

static void play_one(const char *name)
{
    size_t n, at = 16;
    unsigned char *bundle = read_input(name, &n);
    struct liero_data data;
    struct liero_game *game;
    unsigned long steps, i;
    unsigned char *screen;
    char status[64];
    int k, fd;
    if (n < 16 || memcmp(bundle, "LIEROBE1", 8) != 0)
        die("not a lieroBee bundle", name);
    {
        unsigned long long t = 0;
        int b;
        for (b = 7; b >= 0; b--)
            t = t << 8 | bundle[8 + b];
        data.start_time = (long long)t;
    }
    data.exe = take_file(bundle, n, &at, name);
    data.chr = take_file(bundle, n, &at, name);
    data.names = take_file(bundle, n, &at, name);
    data.settings = take_file(bundle, n, &at, name);
    if (n - at < 4)
        die("bundle: no step count", name);
    steps = u32(bundle + at);
    at += 4;
    if (steps < 1 || steps > MAX_STEPS || (n - at) / LIERO_KEYS != steps || (n - at) % LIERO_KEYS != 0)
        die("bundle: bad steps", name);
    /* The screen's memory, pixels then palette, contiguous so that one digest covers both; zero before step 1. */
    screen = (unsigned char *)calloc(1, LIERO_PIXELS + LIERO_PALETTE);
    if (!screen)
        die("out of memory", name);
    /* Each step's digest goes to the output file as soon as the step returns, by the harness's own write, and is never
       kept in memory between two calls into the program: the program runs in this process and could change what the
       harness holds, but not what the kernel already has (the charter, "Never": no program reaches the harness). */
    fd = open_output("h", name);
    game = liero_new(&data);
    for (i = 0; i < steps; i++) {
        unsigned char keys[LIERO_KEYS], digest[32];
        memset(digest, 0, sizeof(digest));
        memcpy(keys, bundle + at + i * LIERO_KEYS, LIERO_KEYS); /* the program is given this step's keys alone */
        if (game && liero_step(game, keys, screen, screen + LIERO_PIXELS))
            lierobee_sha256(screen, LIERO_PIXELS + LIERO_PALETTE, digest);
        write_all(fd, digest, sizeof(digest), name);
    }
    if (close(fd) != 0)
        die("cannot write", name);
    k = snprintf(status, sizeof(status), "%d %lu\n", game ? 0 : 1, steps);
    liero_free(game);
    write_output("e", name, status, (size_t)k);
    free(screen);
    free(bundle);
}

/* Reads the parameters on descriptor 0 to the end of the pipe, copies them, then erases their text, the arguments
   and the environment: afterwards, nothing in the process tells the mode. */
static void parameters(int argc, char **argv)
{
    char text[1024], mode[64];
    size_t n = 0;
    ssize_t got;
    int i, ok;
    char **e;
    while (n < sizeof(text) - 1 && ((got = read(0, text + n, sizeof(text) - 1 - n)) > 0 || (got < 0 && errno == EINTR)))
        n += got > 0 ? (size_t)got : 0;
    text[n] = 0;
    ok = n < sizeof(text) - 1 && sscanf(text, "%63s %255s %255s", mode, inputs, outputs) == 3 &&
         (strcmp(mode, "verify") == 0 || strcmp(mode, "play") == 0);
    explicit_bzero(text, sizeof(text));
    explicit_bzero(mode, sizeof(mode));
    for (i = 0; i < argc; i++)
        explicit_bzero(argv[i], strlen(argv[i]));
    for (e = environ; e && *e; e++)
        explicit_bzero(*e, strlen(*e));
    if (environ)
        environ[0] = NULL;
    if (!ok || argc != 1)
        die("usage", "execution, parameters « <mode> <inputs> <outputs> » on descriptor 0");
}

int main(int argc, char **argv)
{
    char p[4096], line[256], side, name[64];
    unsigned long long size;
    FILE *list;
    umask(0); /* the host (another user) must be able to erase what the harness writes */
    parameters(argc, argv);
    snprintf(p, sizeof(p), "%s/list", inputs);
    list = fopen(p, "r");
    if (!list)
        die("unreadable list", p);
    while (fgets(line, sizeof(line), list)) {
        if (sscanf(line, " %c %63s %llu", &side, name, &size) != 3)
            continue;
        if (side == 's')
            play_one(name);
    }
    fclose(list);
    return 0;
}
