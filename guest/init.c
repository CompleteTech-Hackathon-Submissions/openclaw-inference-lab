/* OC-033: guest PID 1 only. No shell, external programs, or persistent storage. */
#define _GNU_SOURCE
#include <fcntl.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/utsname.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>

#define KNOB "/proc/sys/vm/swappiness"
#define BLOCK 4096u
#define BLOCKS 1024u
#define SAMPLES 7
static unsigned char source[BLOCK * BLOCKS], result[BLOCK * BLOCKS];

static int read_knob(void) {
    int n = -1;
    FILE *f = fopen(KNOB, "r");
    if (f) {
        if (fscanf(f, "%d", &n) != 1) n = -1;
        fclose(f);
    }
    return n;
}

static int set_knob(int n) {
    char buf[16];
    int len = snprintf(buf, sizeof buf, "%d\n", n);
    int fd = open(KNOB, O_WRONLY);
    if (fd < 0) return 0;
    int ok = write(fd, buf, len) == len;
    return close(fd) == 0 && ok;
}

static uint64_t now_ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &t)) return 0;
    return (uint64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

/* One task, one empty pipe. Each write fits PIPE_BUF; never queue two. */
static int measure(uint64_t samples[SAMPLES], uint32_t *digest) {
    int p[2];
    if (pipe(p)) return 0;
    for (size_t j = 0; j < sizeof source; ++j) {
        unsigned b = j / BLOCK;
        source[j] = (unsigned char)(17 * j + 31 * b + b / 256);
    }
    for (int round = -1; round < SAMPLES; ++round) {
        uint64_t start = now_ns();
        for (size_t i = 0; i < sizeof source; i += BLOCK) {
            if (write(p[1], source + i, BLOCK) != BLOCK ||
                read(p[0], result + i, BLOCK) != BLOCK) return 0;
        }
        uint64_t end = now_ns();
        if (!start || end <= start || memcmp(source, result, sizeof result)) return 0;
        if (round >= 0) samples[round] = end - start;
    }
    uint32_t crc = UINT32_MAX;
    for (size_t j = 0; j < sizeof result; ++j) {
        crc ^= result[j];
        for (int i = 0; i < 8; ++i)
            crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0u);
    }
    *digest = ~crc;
    return 1;
}

static void run(char *challenge, int drill) {
    struct utsname u;
    if (uname(&u) || strcmp(u.machine, "x86_64") ||
        mount("proc", "/proc", "proc", MS_NOSUID | MS_NODEV | MS_NOEXEC, NULL)) return;
    int serial = open("/dev/ttyS0", O_WRONLY | O_NOCTTY);
    if (serial < 0) return;
    if (drill) {
        dprintf(serial, "\nOCG1 STALL %s %s\n", challenge, u.release);
        tcdrain(serial);
        for (;;) pause();  /* only the external watchdog can complete this drill */
    }

    int before = read_knob();
    if (before != 60) return;
    int wrote = set_knob(10);
    int changed = read_knob();
    int undone = set_knob(before);  /* even after an unsuccessful write/read */
    int restored = read_knob();
    if (!wrote || changed != 10 || !undone || restored != before) return;

    uint64_t ns[SAMPLES];
    uint32_t digest;
    if (!measure(ns, &digest)) return;
    dprintf(serial, "\nOCG1 OK %s %s %d %d %d %08" PRIx32,
            challenge, u.release, before, changed, restored, digest);
    for (int i = 0; i < SAMPLES; ++i) dprintf(serial, " %" PRIu64, ns[i]);
    dprintf(serial, "\n");
    tcdrain(serial);
}

int main(void) {
    if (getpid() != 1) return 1;
    char token[34];
    int fd = open("/challenge", O_RDONLY);
    if (fd < 0 || read(fd, token, sizeof token) != 33 ||
        (token[32] != 'B' && token[32] != 'D')) return 1;
    int drill = token[32] == 'D';
    token[32] = '\0';
    if (strspn(token, "0123456789abcdef") != 32) return 1;
    run(token, drill);
    reboot(RB_POWER_OFF);
    reboot(RB_AUTOBOOT);  /* QEMU -no-reboot */
    for (;;) pause();
}
