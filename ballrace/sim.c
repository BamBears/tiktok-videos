// Two-box floor-breaker simulation. Exact parabolic integration, elastic contacts.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define MAXP 200000
#define MAXF 32

typedef struct {
  double xl, xr, yt, yb;
  double floorY[MAXF + 1];
  int floor;                 // active floor 1..nf, nf+1 = all broken
  double remaining, count, mult, w;
  int np;
  float *x, *y, *vx, *vy;
  double r, lastBreak, breakX, winTime;
  int won, hold, holdBi;
} Box;

static double G = 849.0, STROKE = 6.0, TH_BASE = 25, TH_GROW = 7;
static int CAP = 24000, NF = 16;
static uint64_t rng = 88172645463325252ULL;
static double urand(void){ rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (rng >> 11) * (1.0/9007199254740992.0); }
static double threshold(int k){ return round(TH_BASE * pow(TH_GROW, k - 1)); }

static double radiusFor(double n){
  double L = log10(n < 1 ? 1 : n);
  double xs[] = {0, 1, 2, 3, 4, 30};
  double rs[] = {9.4, 9.4, 7.4, 3.4, 3.0, 3.0};
  for (int i = 0; i < 5; i++) if (L <= xs[i+1]) { double f = (L - xs[i])/(xs[i+1]-xs[i]); return rs[i] + f*(rs[i+1]-rs[i]); }
  return 2.0;
}

static FILE *ev;
static double clipOffset;

static void splitBox(Box *b, int breaker){
  double newCount = b->count * b->mult;
  long want = (long)b->np * (long)b->mult;
  int newNp = want > CAP ? CAP : (int)want;
  int old = b->np, base = newNp / old, rem = newNp - base * old;
  float *nx = malloc(sizeof(float)*newNp), *ny = malloc(sizeof(float)*newNp), *nvx = malloc(sizeof(float)*newNp), *nvy = malloc(sizeof(float)*newNp);
  int o = 0;
  for (int i = 0; i < old; i++) {
    int c = base + (i < rem ? 1 : 0);
    for (int j = 0; j < c; j++) {
      double ang = urand() * 2 * M_PI, sp = (i == breaker) ? 140 + urand() * 260 : 40 + urand() * 200;
      double off = (i == breaker && old < 50) ? urand() * b->r * 0.9 : 0;
      nx[o] = b->x[i] + off * cos(ang); ny[o] = b->y[i] + off * sin(ang);
      nvx[o] = b->vx[i] + sp * cos(ang);
      nvy[o] = b->vy[i] * (i == breaker ? 0.35 : 1.0) + sp * sin(ang);
      o++;
    }
  }
  free(b->x); free(b->y); free(b->vx); free(b->vy);
  b->x = nx; b->y = ny; b->vx = nvx; b->vy = nvy; b->np = o;
  b->count = newCount; b->w = newCount / o; b->r = radiusFor(newCount);
}

static inline double floorTOI(double y, double vy, double dt, double surf){
  double a = 0.5*G, c = y - surf;
  if (c >= 0) return 0;
  double disc = vy*vy - 4*a*c; if (disc < 0) return -1;
  double t = (-vy + sqrt(disc)) / (2*a);
  return (t >= 0 && t <= dt) ? t : -1;
}

typedef struct { int i; double t; } Hit;
static Hit hits[MAXP];
static char mark[MAXP];
static int cmpHit(const void *a, const void *b){ double d = ((Hit*)a)->t - ((Hit*)b)->t; return d < 0 ? -1 : d > 0; }

static void stepBox(Box *b, int side, double t0, double dt){
  if (b->hold) return;
  double inL = b->xl + STROKE/2, inR = b->xr - STROKE/2, inT = b->yt + STROKE/2;
  int live = b->floor <= NF;
  double surf = live ? b->floorY[b->floor] - 1.0 - b->r : 1e9;
  int nh = 0;
  if (live) for (int i = 0; i < b->np; i++) {
    double tc = floorTOI(b->y[i], b->vy[i], dt, surf);
    if (tc >= 0 && b->vy[i] + G*tc > 0) { hits[nh].i = i; hits[nh].t = tc; nh++; }
  }
  int breakAt = -1;
  if (nh) {
    if (b->remaining <= nh * b->w + 1e-9) qsort(hits, nh, sizeof(Hit), cmpHit);
    for (int h = 0; h < nh; h++) {
      b->remaining -= b->w;
      if (b->remaining <= 1e-6 * b->w) { b->remaining = 0; breakAt = h; break; }
    }
    int lim = breakAt >= 0 ? breakAt + 1 : nh; double tf = 1e9;
    for (int h = 0; h < lim; h++) if (hits[h].t < tf) tf = hits[h].t;
    double ts = t0 + tf - clipOffset;
    if (ts >= -0.05) fprintf(ev, "H %d %.6f %d\n", side, ts, lim);
  }
  memset(mark, 0, b->np);
  int bounced = (breakAt >= 0) ? breakAt : nh;
  for (int h = 0; h < bounced; h++) mark[hits[h].i] = 1;
  for (int i = 0; i < b->np; i++) {
    double x = b->x[i], y = b->y[i], vx = b->vx[i], vy = b->vy[i], r = b->r;
    if (mark[i]) {
      double tc = floorTOI(y, vy, dt, surf); if (tc < 0) tc = 0;
      double tl = dt - tc;
      vy = -(vy + G*tc); y = surf; x += vx * tc;
      y = y + vy*tl + 0.5*G*tl*tl; vy += G*tl; x += vx*tl;
    } else {
      y = y + vy*dt + 0.5*G*dt*dt; vy += G*dt; x += vx*dt;
    }
    if (y < inT + r) { y = 2*(inT + r) - y; if (vy < 0) vy = -vy; }
    if (x < inL + r) { x = 2*(inL + r) - x; vx = fabs(vx); }
    if (x > inR - r) { x = 2*(inR - r) - x; vx = -fabs(vx); }
    if (live && breakAt < 0 && y > surf) { y = 2*surf - y; if (vy > 0) vy = -vy; }
    b->x[i] = x; b->y[i] = y; b->vx[i] = vx; b->vy[i] = vy;
  }
  if (breakAt >= 0) {
    int bi = hits[breakAt].i; double bt = hits[breakAt].t;
    fprintf(ev, "B %d %.6f %d\n", side, t0 + bt - clipOffset, b->floor);
    b->x[bi] -= b->vx[bi] * (dt - bt);
    b->y[bi] = surf; b->vy[bi] -= G*(dt - bt);
    b->breakX = b->x[bi];
    b->hold = 1; b->holdBi = bi;   // show the contact frame, split after it
  }
  if (!live) {
    int o = 0;
    for (int i = 0; i < b->np; i++) if (b->y[i] < 1960) { b->x[o]=b->x[i]; b->y[o]=b->y[i]; b->vx[o]=b->vx[i]; b->vy[o]=b->vy[i]; o++; }
    b->np = o;
  }
}

int main(int argc, char **argv){
  FILE *cf = fopen(argv[1], "r");
  double preroll, dur; int fps, sub; unsigned long seed; char evpath[512];
  int n0[2]; double m[2], startRem[2], startApex[2], spread[2];
  if (fscanf(cf, "%lf %lf %d %d %lu %d %511s %d %lf %lf", &preroll, &dur, &fps, &sub, &seed, &CAP, evpath, &NF, &TH_BASE, &TH_GROW) != 10) return 2;
  for (int s = 0; s < 2; s++) if (fscanf(cf, "%d %lf %lf %lf %lf", &n0[s], &m[s], &startRem[s], &startApex[s], &spread[s]) != 5) return 3;
  fclose(cf);
  int quiet = argc > 2;  // sim-only: no frame output
  rng ^= seed * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) urand();
  ev = fopen(evpath, "w"); setvbuf(ev, NULL, _IOLBF, 0);
  clipOffset = preroll;
  Box B[2];
  double xls[2] = {68, 572}, xrs[2] = {506, 1010};
  for (int s = 0; s < 2; s++) {
    Box *b = &B[s]; memset(b, 0, sizeof(Box));
    b->xl = xls[s]; b->xr = xrs[s]; b->yt = 542; b->yb = 1641;
    for (int k = 1; k <= NF; k++) b->floorY[k] = b->yt + k * (b->yb - b->yt) / NF;
    b->floor = 1; b->remaining = startRem[s] > 0 ? startRem[s] : threshold(1);
    b->count = n0[s]; b->mult = m[s];
    b->np = n0[s] > CAP ? CAP : n0[s]; b->w = b->count / b->np;
    b->r = radiusFor(b->count);
    b->x = malloc(sizeof(float)*b->np); b->y = malloc(sizeof(float)*b->np); b->vx = malloc(sizeof(float)*b->np); b->vy = malloc(sizeof(float)*b->np);
    double inL = b->xl + STROKE/2 + b->r, inR = b->xr - STROKE/2 - b->r, inT = b->yt + STROKE/2 + b->r;
    double surf = b->floorY[1] - 1.0 - b->r;
    for (int i = 0; i < b->np; i++) {
      b->x[i] = inL + urand() * (inR - inL);
      if (b->np <= 5) {
        double ap = startApex[s] * (0.7 + 0.3 * urand()); if (surf - ap < inT) ap = surf - inT;
        b->y[i] = surf - ap; b->vy[i] = 0;
        b->vx[i] = (urand() < 0.5 ? -1 : 1) * spread[s] * (0.8 + 0.4 * urand());
      } else {
        b->y[i] = inT + urand() * (surf - inT) * 0.6;
        double ang = urand() * 2 * M_PI, sp = urand() * spread[s];
        b->vx[i] = sp * cos(ang); b->vy[i] = sp * sin(ang);
      }
    }
    b->lastBreak = -100; b->winTime = -1;
  }
  double dt = 1.0 / (fps * sub);
  long totalSteps = llround((preroll + dur) * fps * sub), preSteps = llround(preroll * fps * sub);
  static float buf[2*MAXP];
  for (long st = 0; st <= totalSteps; st++) {
    double t = st * dt;
    int frameStep = st >= preSteps && (st - preSteps) % sub == 0;
    if (frameStep && !quiet) {
      double hdr[20] = {0};
      hdr[0] = 20251215; hdr[1] = (st - preSteps) / sub;
      for (int s = 0; s < 2; s++) {
        Box *b = &B[s]; double *h = hdr + 2 + s*9;
        h[0] = b->np; h[1] = b->r; h[2] = b->floor; h[3] = b->count; h[4] = ceil(b->remaining - 1e-6 * b->w);
        h[5] = b->lastBreak; h[6] = b->winTime; h[7] = b->breakX; h[8] = b->hold;
      }
      fwrite(hdr, sizeof(double), 20, stdout);
      for (int s = 0; s < 2; s++) {
        for (int i = 0; i < B[s].np; i++) { buf[2*i] = B[s].x[i]; buf[2*i+1] = B[s].y[i]; }
        fwrite(buf, sizeof(float), 2*B[s].np, stdout);
      }
      fflush(stdout);
    }
    // release held breaks right after the contact frame was shown
    for (int s = 0; s < 2; s++) if (B[s].hold && (frameStep || st < preSteps)) {
      Box *b = &B[s]; b->hold = 0; b->lastBreak = t - clipOffset; b->floor++;
      if (b->floor <= NF) { b->remaining = threshold(b->floor); splitBox(b, b->holdBi); }
      else { b->won = 1; b->winTime = t - clipOffset; b->count *= b->mult; fprintf(ev, "W %d %.6f 0\n", s, b->winTime); for (int q = 0; q < 2; q++) fprintf(ev, "S %d %d %.0f %.0f\n", q, B[q].floor, B[q].remaining, threshold(B[q].floor)); }
    }
    if (st == totalSteps) break;
    for (int s = 0; s < 2; s++) stepBox(&B[s], s, t, dt);
    if (quiet && (B[0].won || B[1].won) && t - clipOffset > (B[0].won ? B[0].winTime : B[1].winTime) + 0.1) break;
  }
  fclose(ev);
  return 0;
}
