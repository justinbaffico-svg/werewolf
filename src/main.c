/* Platform layer: WebAssembly exports, the Miyoo Mini Plus, and a headless runner for tests. */
#include "game.h"
#include <stdio.h>
#include <stdlib.h>

static int adopt_save(const Save *in) {
    if (in->magic != SAVE_MAGIC || in->version != SAVE_VERSION || in->size != sizeof(Save) || in->room >= room_count) return 0;
    G.s = *in;
    G.has_save = 1;
    int ok = 0; /* always wake at a real resting place, whatever the file says */
    for (int i = 0; i < rooms[G.s.room].nspawn; i++) {
        const Spawn *s = &rooms[G.s.room].spawns[i];
        if (s->kind == K_SHRINE) G.s.sx = s->x, G.s.sy = s->y, ok = 1;
    }
    if (!ok) G.s.room = 0, G.s.sx = 9 * TS + 8, G.s.sy = 14 * TS;
    for (int i = 0; i < 2; i++) if (G.s.opt[i] > 10) G.s.opt[i] = 7;
    snd(2, G.s.opt[OPT_MUS]);
    snd(3, G.s.opt[OPT_SFX]);
    return 1;
}

#ifdef __wasm__
#define API(n) __attribute__((export_name(#n)))
static Save io;
static int16_t pcm[2048];
API(ww_init) void ww_init(int w) { game_boot(w); }
API(ww_resize) void ww_resize(int w) { VW = w < 320 ? 320 : w > VW_MAX ? VW_MAX : w & ~1; }
API(ww_tick) void ww_tick(int b) { game_tick((unsigned)b); }
API(ww_frame) u32 *ww_frame(void) { game_draw(); return fb; }
API(ww_audio) int16_t *ww_audio(int n) { audio_render(pcm, n > 2048 ? 2048 : n); return pcm; }
API(ww_platform) void ww_platform(int p) { G.platform = p; }
API(ww_ui) int ww_ui(void) {
    int a = G.s.abil, play = G.screen == S_PLAY;
    return play | G.p.wolf << 1 | !!(a & A_WOLF) << 2 | !!(a & A_BRAND) << 3 | !!(a & A_POUNCE) << 4 | !!(a & A_HOWL) << 5 | !play << 6 | (play && G.near_ >= 0) << 7 | (G.screen == S_TITLE) << 8;
}
API(ww_rumble) int ww_rumble(void) { int r = G.rumble; G.rumble = 0; return r > 255 ? 255 : r; }
API(ww_save_ptr) void *ww_save_ptr(void) { return &io; }
API(ww_save_size) int ww_save_size(void) { return sizeof(Save); }
API(ww_save_dirty) int ww_save_dirty(void) { if (!G.saved_dirty) return 0; G.saved_dirty = 0; io = G.s; return 1; }
API(ww_load) int ww_load(int n) { return n == (int)sizeof(Save) && adopt_save(&io); }
API(ww_tap) int ww_tap(int x, int y) { return ui_tap(x, y); }
API(ww_pause) void ww_pause(void) { if (G.screen == S_PLAY && !G.dead_t) go(S_PAUSE); }
#else
#include <time.h>
#include <unistd.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec + (double)t.tv_nsec * 1e-9; }
int ppm(const char *path) {
    FILE *f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "P6 %d %d 255\n", VW, VH);
    for (int i = 0; i < VW * VH; i++) { u32 c = fb[i]; fputc((int)(c >> 16 & 255), f); fputc((int)(c >> 8 & 255), f); fputc((int)(c & 255), f); }
    return fclose(f) == 0;
}
#ifdef __linux__
#include <errno.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <linux/input.h>
#include <poll.h>
#include <signal.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/soundcard.h>
#include <sys/wait.h>
static volatile sig_atomic_t stopped;
static void stop(int s) { (void)s; stopped = 1; }
/* The sound card can block, so a small child process owns it and hears commands through a pipe. */
static int snd_pipe = -1;
static pid_t snd_pid = -1;
static void sound_start(void) {
    int dsp = open("/dev/dsp", O_WRONLY | O_NONBLOCK);
    if (dsp < 0) return;
    int fmt = AFMT_S16_LE, ch = 1, rate = 22050, frag = (4 << 16) | 9;
    (void)ioctl(dsp, SNDCTL_DSP_SETFRAGMENT, &frag);
    if (ioctl(dsp, SNDCTL_DSP_SETFMT, &fmt) < 0 || fmt != AFMT_S16_LE || ioctl(dsp, SNDCTL_DSP_CHANNELS, &ch) < 0 || ch != 1 || ioctl(dsp, SNDCTL_DSP_SPEED, &rate) < 0 || rate != 22050) { close(dsp); return; }
    int p[2];
    if (pipe(p) < 0) { close(dsp); return; }
    fcntl(p[0], F_SETFL, O_NONBLOCK); fcntl(p[1], F_SETFL, O_NONBLOCK);
    snd_pid = fork();
    if (snd_pid == 0) {
        close(p[1]);
        signal(SIGTERM, SIG_DFL); signal(SIGINT, SIG_DFL);
        struct pollfd fd[2] = {{p[0], POLLIN, 0}, {dsp, POLLOUT, 0}};
        static int16_t buf[256];
        const char *pcm = NULL;
        int left = 0;
        for (;;) {
            if (poll(fd, 2, 500) < 0) { if (errno == EINTR) continue; break; }
            if (fd[0].revents & (POLLHUP | POLLERR) || fd[1].revents & (POLLHUP | POLLERR)) break;
            if (fd[0].revents & POLLIN) { u8 c[2]; while (read(p[0], c, 2) == 2) audio_command(c[0], c[1]); }
            if (fd[1].revents & POLLOUT) {
                if (!left) { audio_render(buf, 256); pcm = (const char *)buf; left = 512; }
                ssize_t n = write(dsp, pcm, (size_t)left);
                if (n > 0) pcm += n, left -= (int)n;
                else if (n == 0 || (errno != EAGAIN && errno != EINTR)) break;
            }
        }
        _exit(0);
    }
    close(dsp); close(p[0]);
    if (snd_pid < 0) { close(p[1]); return; }
    signal(SIGPIPE, SIG_IGN);
    snd_pipe = p[1];
}
void device_sound(u8 kind, u8 value) { u8 c[2] = {kind, value}; if (snd_pipe >= 0 && write(snd_pipe, c, 2) < 0 && errno == EPIPE) close(snd_pipe), snd_pipe = -1; }
static unsigned button(int code) {
    switch (code) {
    case 103: return B_UP; case 108: return B_DOWN; case 105: return B_LEFT; case 106: return B_RIGHT;
    case 57: return B_SPEC; /* A */ case 29: return B_JUMP; /* B */ case 42: return B_SHIFT; /* X */ case 56: return B_ATK; /* Y */
    case 18: case 20: case 15: case 14: return B_POUNCE;
    case 28: return B_START; case 97: return B_MAP; default: return 0;
    }
}
static void save_file(void) {
    FILE *f = fopen("save.tmp", "wb");
    if (!f) return;
    int ok = fwrite(&G.s, sizeof G.s, 1, f) == 1 && !fflush(f) && !fsync(fileno(f));
    if (fclose(f) || !ok) { unlink("save.tmp"); return; }
    rename("save.tmp", "save.dat");
}
static int run_device(int frames) {
    int fd = open("/dev/fb0", O_RDWR), in = open("/dev/input/event0", O_RDONLY | O_NONBLOCK);
    struct fb_var_screeninfo vi; struct fb_fix_screeninfo fx;
    if (fd < 0 || ioctl(fd, FBIOGET_VSCREENINFO, &vi) < 0 || ioctl(fd, FBIOGET_FSCREENINFO, &fx) < 0) { perror("fb0"); return 1; }
    if (vi.xres != 640 || vi.yres != 480 || vi.bits_per_pixel != 32 || vi.yres_virtual < 960 || fx.line_length != 2560) { fprintf(stderr, "unexpected screen %ux%u %ubpp\n", vi.xres, vi.yres, vi.bits_per_pixel); return 1; }
    u32 *mem = mmap(NULL, 640 * 960 * 4, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (mem == MAP_FAILED) { perror("mmap"); return 1; }
    signal(SIGTERM, stop); signal(SIGINT, stop);
    game_boot(320);
    FILE *f = fopen("save.dat", "rb");
    if (f) { Save s; if (fread(&s, sizeof s, 1, f) == 1) adopt_save(&s); fclose(f); }
    sound_start();
    device_sound(2, G.s.opt[OPT_MUS]); device_sound(3, G.s.opt[OPT_SFX]); device_sound(0, MUS_TITLE);
    unsigned held = 0, edge = 0;
    int page = (int)(vi.yoffset / 480) & 1, shown = 0;
    double next = now(), work = 0, worst = 0;
    static u32 line[640];
    while (!stopped && (!frames || shown < frames)) {
        struct input_event ev;
        while (in >= 0 && read(in, &ev, sizeof ev) == (ssize_t)sizeof ev) {
            if (ev.type != EV_KEY) continue;
            if (ev.code == 1 && ev.value == 1) stopped = 1; /* Menu goes home */
            unsigned b = button(ev.code);
            if (ev.value) { if (!(held & b)) edge |= b; held |= b; } else held &= ~b;
        }
        double t = now();
        if (t < next) { struct timespec ts = {(time_t)next, (long)((next - (double)(time_t)next) * 1e9)}; clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, NULL); }
        int n = 1;
        double lag = now() - next;
        if (lag > .25) next = now(); else if (lag > 0) n += (int)(lag * 60);
        if (n > 3) n = 3;
        next += n / 60.0;
        double t0 = now();
        while (n--) { game_tick(held | edge); edge = 0; }
        game_draw();
        page ^= 1;
        u32 *dst = mem + page * 640 * 480; /* the panel is mounted upside down */
        for (int y = 0; y < 240; y++) {
            const u32 *s = fb + (239 - y) * 320;
            for (int x = 0; x < 320; x++) line[x * 2] = line[x * 2 + 1] = s[319 - x];
            memcpy(dst + y * 2 * 640, line, 2560);
            memcpy(dst + (y * 2 + 1) * 640, line, 2560);
        }
        vi.yoffset = (unsigned)page * 480;
        ioctl(fd, FBIOPAN_DISPLAY, &vi);
        if (G.saved_dirty) G.saved_dirty = 0, save_file();
        double w = now() - t0;
        work += w; if (w > worst) worst = w;
        shown++;
    }
    if (G.screen != S_TITLE && G.has_save) save_file();
    printf("frames %d avg %.2f ms worst %.2f ms\n", shown, work * 1000 / (shown ? shown : 1), worst * 1000);
    if (snd_pipe >= 0) close(snd_pipe);
    if (snd_pid > 0) kill(snd_pid, SIGTERM), waitpid(snd_pid, NULL, 0);
    return 0;
}
int main(int c, char **v) { return run_device(c > 2 && !strcmp(v[1], "--frames") ? atoi(v[2]) : 0); }
#else
extern int test_main(int, char **);
int main(int c, char **v) { (void)now; (void)adopt_save; return test_main(c, v); }
#endif
#endif
