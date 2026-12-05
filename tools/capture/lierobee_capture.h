/* lieroBee's deterministic capture, built into DOSBox 0.74-3 (Debian's source package dosbox_0.74-3-5) by
   dosbox-lierobee.patch. GPL-2.0-or-later, like DOSBox. Included at the end of src/hardware/vga_draw.cpp.

   Inactive unless the environment gives LIEROBEE_OUT. When active:
   - DOSBox runs in fast-forward (no wall-clock pacing): emulated time advances only by emulated ticks, at the fixed
     cycles of the configuration, so what the program sees does not depend on the host's speed or load;
   - the host's clock is never read: DOS's date, the BIOS tick count and the CMOS clock start at LIEROBEE_EPOCH
     (seconds since 1970, UTC; default 915192000, 1 January 1999 at noon) and advance with emulated time;
   - each vertical timer (frame start) gets an index, 1, 2, ...; the key script LIEROBEE_KEYS (lines « FRAME HEX »,
     FRAME ascending, HEX raw keyboard bytes: set-1 make codes, 0x80|code to release, e0 prefixes as a keyboard
     sends them) feeds its bytes to the keyboard controller at the start of that frame;
   - each frame drawn is written: its lines as the VGA draws them (palette indices for 8-bit modes), then 768 bytes,
     the palette as displayed (the DAC's 6-bit red, green, blue of index i AND the pel mask), as LIEROBEE_OUT/f/<SHA-256
     of those bytes>.bin, once; and one line « FRAME MS WIDTH HEIGHT BPP SHA256 » in LIEROBEE_OUT/frames.tsv, MS the
     emulated time of the frame's start in milliseconds;
   - after frame LIEROBEE_FRAMES has started, the files are closed and DOSBox exits with 0. */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <errno.h>
#include <unistd.h>
#include <sys/stat.h>

#include "lierobee_sha256.c"

void KEYBOARD_AddRaw(Bit8u code);

#define LB_MAXW 2048
#define LB_MAXH 1024

static struct {
	int ready, active;
	char out[900];
	FILE *index, *keys;
	unsigned long frame, last, next_frame;
	char next_hex[256];
	int has_next, collecting;
	double start_ms;
	unsigned width, bytes, lines;
	unsigned char buf[LB_MAXW * LB_MAXH + 768];
	time_t epoch;
} lb;

static void lb_fail(const char *what) {
	fprintf(stderr, "lierobee: %s\n", what);
	_exit(3);
}

static void lb_read_key(void) {
	char line[300];
	unsigned long f;
	lb.has_next = 0;
	while (lb.keys && fgets(line, sizeof(line), lb.keys)) {
		if (line[0] == '#' || line[0] == '\n') continue;
		if (sscanf(line, "%lu %255s", &f, lb.next_hex) != 2 || strlen(lb.next_hex) % 2) lb_fail("bad key line");
		if (f < lb.next_frame) lb_fail("key lines out of order");
		lb.next_frame = f;
		lb.has_next = 1;
		return;
	}
}

static void lb_init(void) {
	const char *out, *keys, *frames, *epoch;
	char p[1024];
	if (lb.ready) return;
	lb.ready = 1;
	out = getenv("LIEROBEE_OUT");
	if (!out || !*out) return;
	if (strlen(out) >= sizeof(lb.out)) lb_fail("LIEROBEE_OUT too long");
	strcpy(lb.out, out);
	snprintf(p, sizeof(p), "%s/f", lb.out);
	if (mkdir(p, 0777) != 0 && errno != EEXIST) lb_fail("cannot make the frames folder");
	snprintf(p, sizeof(p), "%s/frames.tsv", lb.out);
	if (!(lb.index = fopen(p, "w"))) lb_fail("cannot write frames.tsv");
	keys = getenv("LIEROBEE_KEYS");
	if (keys && *keys && !(lb.keys = fopen(keys, "r"))) lb_fail("cannot read LIEROBEE_KEYS");
	frames = getenv("LIEROBEE_FRAMES");
	lb.last = frames ? strtoul(frames, NULL, 10) : 0;
	if (!lb.last) lb_fail("LIEROBEE_FRAMES: a positive number of frames");
	epoch = getenv("LIEROBEE_EPOCH");
	lb.epoch = (time_t)(epoch ? strtoll(epoch, NULL, 10) : 915192000LL);
	lb.next_frame = 0;
	lb_read_key();
	lb.active = 1;
}

int LIEROBEE_Active(void) {
	lb_init();
	return lb.active;
}

/* The host's clock, replaced: the epoch plus emulated seconds. */
time_t LIEROBEE_Time(void) {
	lb_init();
	if (!lb.active) return time(NULL);
	return lb.epoch + (time_t)(PIC_Ticks / 1000);
}

static void lb_feed(const char *hex) {
	unsigned v;
	for (; hex[0] && hex[1]; hex += 2) {
		if (sscanf(hex, "%2x", &v) != 1) lb_fail("bad key bytes");
		KEYBOARD_AddRaw((Bit8u)v);
	}
}

static void LIEROBEE_FrameStart(void) {
	lb_init();
	if (!lb.active) return;
	lb.frame++;
	if (lb.frame > lb.last) {
		if (fclose(lb.index) != 0) lb_fail("cannot close frames.tsv");
		_exit(0);
	}
	lb.collecting = 1;
	lb.lines = 0;
	lb.start_ms = PIC_FullIndex();
	lb.width = (unsigned)vga.draw.width;
	lb.bytes = lb.width * (vga.draw.bpp == 32 ? 4 : vga.draw.bpp == 16 ? 2 : 1);
	if (lb.bytes > LB_MAXW) lb.collecting = 0;
	while (lb.has_next && lb.next_frame == lb.frame) {
		lb_feed(lb.next_hex);
		lb_read_key();
	}
	if (lb.has_next && lb.next_frame < lb.frame) lb_fail("key line for a frame already past");
}

static void LIEROBEE_Line(Bitu line, const Bit8u *data) {
	if (!lb.active || !lb.collecting) return;
	if (line >= LB_MAXH) { lb.collecting = 0; return; }
	memcpy(lb.buf + line * lb.bytes, data, lb.bytes);
	if (line + 1 > lb.lines) lb.lines = (unsigned)line + 1;
}

static void LIEROBEE_FrameDone(void) {
	unsigned char digest[32];
	char hex[65], p[1100];
	size_t n;
	unsigned i;
	FILE *f;
	struct stat st;
	if (!lb.active || !lb.collecting) return;
	lb.collecting = 0;
	n = (size_t)lb.bytes * lb.lines;
	for (i = 0; i < 256; i++) {
		Bit8u m = (Bit8u)(i & vga.dac.pel_mask);
		lb.buf[n + 3 * i] = vga.dac.rgb[m].red;
		lb.buf[n + 3 * i + 1] = vga.dac.rgb[m].green;
		lb.buf[n + 3 * i + 2] = vga.dac.rgb[m].blue;
	}
	lierobee_sha256(lb.buf, n + 768, digest);
	for (i = 0; i < 32; i++) sprintf(hex + 2 * i, "%02x", digest[i]);
	snprintf(p, sizeof(p), "%s/f/%s.bin", lb.out, hex);
	if (stat(p, &st) != 0) {
		if (!(f = fopen(p, "wb")) || fwrite(lb.buf, 1, n + 768, f) != n + 768 || fclose(f) != 0) lb_fail("cannot write a frame");
	}
	fprintf(lb.index, "%lu %.6f %u %u %u %s\n", lb.frame, lb.start_ms, lb.width, lb.lines, (unsigned)vga.draw.bpp, hex);
}
