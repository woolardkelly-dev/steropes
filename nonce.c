/* Search the nonce for an 80-byte block header (double SHA-256), using all CPU threads.
   Usage: nonce <first 76 header bytes as hex> <target as 64 hex chars, big-endian>
   Prints the nonce, or "none" if no nonce in 0..2^32-1 works (then try the next second). */
#define OPENSSL_SUPPRESS_DEPRECATED
#include <openssl/sha.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static uint8_t hdr[80], target[32];
static volatile int found = 0;
static volatile uint32_t answer;
static int nthreads;

static void unhex(const char *s, uint8_t *out, int n) {
    for (int i = 0; i < n; i++) sscanf(s + 2 * i, "%2hhx", &out[i]);
}
static void be32(uint8_t *p, uint32_t v) { p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; }

static void *work(void *arg) {
    uint64_t id = (uint64_t)(uintptr_t)arg;
    SHA256_CTX mid, iv, c;
    uint8_t blk1[64] = {0}, blk2[64] = {0}, hash[32];
    SHA256_Init(&mid);
    SHA256_Transform(&mid, hdr);            /* first 64 header bytes never change */
    SHA256_Init(&iv);
    memcpy(blk1, hdr + 64, 12);             /* merkle tail, time, bits */
    blk1[16] = 0x80; blk1[62] = 0x02; blk1[63] = 0x80; /* 640-bit message */
    blk2[32] = 0x80; blk2[62] = 0x01; blk2[63] = 0x00; /* 256-bit message */
    for (uint64_t n = id; n <= 0xffffffffULL && !found; n += nthreads) {
        blk1[12] = n; blk1[13] = n >> 8; blk1[14] = n >> 16; blk1[15] = n >> 24;
        c = mid;
        SHA256_Transform(&c, blk1);
        for (int i = 0; i < 8; i++) be32(blk2 + 4 * i, c.h[i]);
        c = iv;
        SHA256_Transform(&c, blk2);
        if (c.h[7] != 0) continue;          /* last 4 bytes must be zero (true for any target at or below difficulty 1) */
        for (int i = 0; i < 8; i++) be32(hash + 4 * i, c.h[i]);
        int ok = 1; /* compare hash (little-endian number) with target (big-endian) */
        for (int i = 0; i < 32; i++) {
            uint8_t a = hash[31 - i];
            if (a < target[i]) break;
            if (a > target[i]) { ok = 0; break; }
        }
        if (ok) { answer = (uint32_t)n; found = 1; }
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc != 3 || strlen(argv[1]) != 152 || strlen(argv[2]) != 64) {
        fprintf(stderr, "usage: nonce <76-byte header hex> <target hex>\n");
        return 2;
    }
    unhex(argv[1], hdr, 76);
    unhex(argv[2], target, 32);
    nthreads = sysconf(_SC_NPROCESSORS_ONLN);
    if (nthreads > 256) nthreads = 256;
    pthread_t t[256];
    for (int i = 0; i < nthreads; i++) pthread_create(&t[i], NULL, work, (void *)(uintptr_t)i);
    for (int i = 0; i < nthreads; i++) pthread_join(t[i], NULL);
    if (found) printf("%u\n", answer); else printf("none\n");
    return 0;
}
