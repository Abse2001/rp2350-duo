// Grid maze router with rip-up and reroute (negotiated congestion) for the RP2350 Duo.
// Input: text from tools/maze_prep.py.  Output: paths per net (tools/maze_post.py turns
// them into SimpleRouteJson traces for tools/inject.ts).
//
// Rules (JLC economy 4-layer): trace 0.127 (wider for power nets), clearance 0.1,
// via 0.45/0.3 through, no via in pad, 0.3 mm copper to board edge.
// Routing layers: top, inner2 (outside the 3V3 / GPU_3V3 pours), bottom.  inner1 = GND.
//
// cc -O2 -o tools/maze tools/maze.c -lm
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define G 0.05
#define CLR 0.10
#define EPS 0.006
#define W0 0.100
#define VR 0.225
#define EDGE 0.30
#define NR 4
#define HAS_INNER1
#define FREE (-1)
#define BLK (-2)

static int NX, NY, N;
static double X0, Y0, X1, Y1;
static int *fixT[NR], *dynT[NR], *fixV, *dynV; static int *ownVia;
static char *jz[2]; static int jumpNet = -1; static int *jzS[2];   /* summed-area tables of jz */
static inline int jz_sum(int side, int i0, int j0, int i1, int j1) {
  if (i0 < 0 || j0 < 0 || i1 >= NX || j1 >= NY) return 1;
  int W = NX + 1; int *S = jzS[side];
  return S[(j1 + 1) * W + i1 + 1] - S[j0 * W + i1 + 1] - S[(j1 + 1) * W + i0] + S[j0 * W + i0]; }
#define JL 20            /* 0402 0R jumper: pad pitch 1.0 mm = 20 cells */
#define JCOST 30.0f
static inline int is_jump(int a, int b) { int ca = a % N, cb = b % N; return a / N == b / N && (abs(ca % NX - cb % NX) + abs(ca / NX - cb / NX)) >= 10; }
static float *hist[NR];

typedef struct { double x, y; int mask; } Pt;
typedef struct { int n; int *s; double sx, sy, ex, ey; int hasS, hasE; } Path;
typedef struct {
  char name[64]; double w; int np; Pt *p;
  int routed, failed, rips; Path *paths; int npaths;
  int plane, goal; int nrect; double rect[8][4];
} Net;
static Net *nets; static int NN;

typedef struct { int kind; double cx, cy, w, h; int mask, net, pad; } Obs;
static Obs *obs; static int NO;
typedef struct { double ax, ay, bx, by, w; int mask, net; } Seg;
static Seg *segs; static int NS;

static inline double cx_(int i) { return X0 + i * G; }
static inline double cy_(int j) { return Y0 + j * G; }
static inline int merge(int o, int n) { if (o == FREE) return n; if (o == n) return o; return BLK; }

static void rast_rect(int *g, double cx, double cy, double hw, double hh, double d, int net) {
  int i0 = (int)floor((cx - hw - d - X0) / G), i1 = (int)ceil((cx + hw + d - X0) / G);
  int j0 = (int)floor((cy - hh - d - Y0) / G), j1 = (int)ceil((cy + hh + d - Y0) / G);
  if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 >= NX) i1 = NX - 1; if (j1 >= NY) j1 = NY - 1;
  for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
    double dx = fabs(cx_(i) - cx) - hw, dy = fabs(cy_(j) - cy) - hh;
    if (dx < 0) dx = 0; if (dy < 0) dy = 0;
    if (dx * dx + dy * dy <= d * d) { int c = j * NX + i; g[c] = merge(g[c], net); }
  }
}
static void rast_seg(int *g, double ax, double ay, double bx, double by, double d, int net) {
  double mnx = fmin(ax, bx) - d, mxx = fmax(ax, bx) + d, mny = fmin(ay, by) - d, mxy = fmax(ay, by) + d;
  int i0 = (int)floor((mnx - X0) / G), i1 = (int)ceil((mxx - X0) / G);
  int j0 = (int)floor((mny - Y0) / G), j1 = (int)ceil((mxy - Y0) / G);
  if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 >= NX) i1 = NX - 1; if (j1 >= NY) j1 = NY - 1;
  double vx = bx - ax, vy = by - ay, L2 = vx * vx + vy * vy;
  for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
    double px = cx_(i) - ax, py = cy_(j) - ay, t = L2 > 0 ? (px * vx + py * vy) / L2 : 0;
    if (t < 0) t = 0; if (t > 1) t = 1;
    double dx = px - t * vx, dy = py - t * vy;
    if (dx * dx + dy * dy <= d * d) { int c = j * NX + i; g[c] = merge(g[c], net); }
  }
}
static void rast_obs(int *g, Obs *o, double d, int net) {
  if (o->kind == 1) rast_seg(g, o->cx, o->cy, o->cx, o->cy, o->w / 2 + d, net);
  else rast_rect(g, o->cx, o->cy, o->w / 2, o->h / 2, d, net);
}

static const int RMASK[NR] = {1, 4, 8, 2};

static void build_fixed(int nf, double (*forbid)[5]) {
  for (int r = 0; r < NR; r++) for (int c = 0; c < N; c++) fixT[r][c] = FREE;
  for (int c = 0; c < N; c++) fixV[c] = FREE;
  // board edge
  for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) {
    double x = cx_(i), y = cy_(j);
    double e = fmin(fmin(x - X0, X1 - x), fmin(y - Y0, Y1 - y));
    int c = j * NX + i;
    if (e < EDGE + W0 / 2) for (int r = 0; r < NR; r++) fixT[r][c] = BLK;
    if (e < EDGE + VR) fixV[c] = BLK;
  }
  for (int k = 0; k < NO; k++) {
    Obs *o = &obs[k];
    int owner = o->net >= 0 ? o->net : BLK;
    for (int r = 0; r < NR; r++) if (o->mask & RMASK[r]) rast_obs(fixT[r], o, CLR + W0 / 2 + EPS, owner);
    int isvia = (o->mask == 15 && !o->pad);
    if (isvia && o->net >= 0) { int ci = (int)lround((o->cx - X0) / G), cj = (int)lround((o->cy - Y0) / G);
      if (ci >= 0 && cj >= 0 && ci < NX && cj < NY) ownVia[cj * NX + ci] = o->net; }
    rast_obs(fixV, o, CLR + VR + EPS, (o->pad || isvia) ? BLK : owner);
  }
  for (int k = 0; k < NS; k++) {
    Seg *q = &segs[k]; int owner = q->net >= 0 ? q->net : BLK;
    for (int r = 0; r < NR; r++) if (q->mask & RMASK[r]) rast_seg(fixT[r], q->ax, q->ay, q->bx, q->by, q->w / 2 + CLR + W0 / 2 + EPS, owner);
    rast_seg(fixV, q->ax, q->ay, q->bx, q->by, q->w / 2 + CLR + VR + EPS, owner);
  }
  for (int k = 0; k < nf; k++) { int m = (int)forbid[k][4];
    if (m & 4) rast_rect(fixT[1], forbid[k][0], forbid[k][1], forbid[k][2] / 2, forbid[k][3] / 2, W0 / 2 + EPS, BLK);
    if ((m & 2) && NR > 3) rast_rect(fixT[NR - 1], forbid[k][0], forbid[k][1], forbid[k][2] / 2, forbid[k][3] / 2, W0 / 2 + EPS, BLK); }
}

/* ---- committed copper of routed nets */
static void commit_net(int n, int *T[NR], int *V, int owner) {
  Net *nt = &nets[n];
  double dT = CLR + nt->w / 2 + W0 / 2 + EPS, dV = CLR + nt->w / 2 + VR + EPS;
  for (int k = 0; k < nt->npaths; k++) {
    Path *p = &nt->paths[k];
    for (int q = 0; q + 1 < p->n; q++) {
      int a = p->s[q], b = p->s[q + 1];
      int ra = a / N, rb = b / N, ca = a % N, cb = b % N;
      double ax = cx_(ca % NX), ay = cy_(ca / NX), bx = cx_(cb % NX), by = cy_(cb / NX);
      if (is_jump(a, b)) {
        rast_seg(T[ra], ax, ay, ax, ay, dT + 0.32, owner); rast_seg(V, ax, ay, ax, ay, dV + 0.32, owner);
        rast_seg(T[ra], bx, by, bx, by, dT + 0.32, owner); rast_seg(V, bx, by, bx, by, dV + 0.32, owner);
      } else if (ra == rb) {
        rast_seg(T[ra], ax, ay, bx, by, dT, owner);
        rast_seg(V, ax, ay, bx, by, dV, owner);
      } else {
        for (int r = 0; r < NR; r++) rast_seg(T[r], ax, ay, ax, ay, CLR + VR + W0 / 2 + EPS, owner);
        rast_seg(V, ax, ay, ax, ay, CLR + 2 * VR + EPS, owner);
      }
    }
  }
}
static void rebuild_dyn(void) {
  for (int r = 0; r < NR; r++) for (int c = 0; c < N; c++) dynT[r][c] = FREE;
  for (int c = 0; c < N; c++) dynV[c] = FREE;
  for (int n = 0; n < NN; n++) if (nets[n].routed) commit_net(n, dynT, dynV, n);
}

/* ---- PathFinder occupancy: number of distinct nets whose keepout covers a cell */
static int *viaNear; static int verbose = 0; static int aliasNet = -1;   /* goal (repair) nets count as this net */ static char *goalCells; static int goalNet = -1;
static int *occT[NR], *occV, *mk[NR + 1]; static int mkStamp = 0; static int *mkList; static int mkN, mkCap;
static void mark_seg(int L, double ax, double ay, double bx, double by, double d) {
  double mnx = fmin(ax, bx) - d, mxx = fmax(ax, bx) + d, mny = fmin(ay, by) - d, mxy = fmax(ay, by) + d;
  int i0 = (int)floor((mnx - X0) / G), i1 = (int)ceil((mxx - X0) / G);
  int j0 = (int)floor((mny - Y0) / G), j1 = (int)ceil((mxy - Y0) / G);
  if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 >= NX) i1 = NX - 1; if (j1 >= NY) j1 = NY - 1;
  double vx = bx - ax, vy = by - ay, L2 = vx * vx + vy * vy;
  for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
    double px = cx_(i) - ax, py = cy_(j) - ay, t = L2 > 0 ? (px * vx + py * vy) / L2 : 0;
    if (t < 0) t = 0; if (t > 1) t = 1;
    double dx = px - t * vx, dy = py - t * vy;
    if (dx * dx + dy * dy <= d * d) { int c = j * NX + i;
      if (mk[L][c] != mkStamp) { mk[L][c] = mkStamp;
        if (mkN == mkCap) { mkCap = mkCap ? mkCap * 2 : 1 << 16; mkList = realloc(mkList, sizeof(int) * mkCap); }
        mkList[mkN++] = L * N + c; } }
  }
}
static void occ_apply(int n, int delta) {
  Net *nt = &nets[n]; mkStamp++; mkN = 0;
  double dT = CLR + nt->w / 2 + W0 / 2 + EPS, dV = CLR + nt->w / 2 + VR + EPS;
  for (int k = 0; k < nt->npaths; k++) {
    Path *p = &nt->paths[k];
    for (int q = 0; q + 1 < p->n; q++) {
      int a = p->s[q], b = p->s[q + 1], ra = a / N, rb = b / N, ca = a % N, cb = b % N;
      double ax = cx_(ca % NX), ay = cy_(ca / NX), bx = cx_(cb % NX), by = cy_(cb / NX);
      if (is_jump(a, b)) { double ux = (bx - ax) / 1.0, uy = (by - ay) / 1.0;
        mark_seg(ra, ax - ux * 0.05, ay - uy * 0.05, ax + ux * 0.05, ay + uy * 0.05, dT + 0.3); mark_seg(NR, ax, ay, ax, ay, dV + 0.3);
        mark_seg(ra, bx - ux * 0.05, by - uy * 0.05, bx + ux * 0.05, by + uy * 0.05, dT + 0.3); mark_seg(NR, bx, by, bx, by, dV + 0.3); }
      else if (ra == rb) { mark_seg(ra, ax, ay, bx, by, dT); mark_seg(NR, ax, ay, bx, by, dV); }
      else { for (int r = 0; r < NR; r++) mark_seg(r, ax, ay, ax, ay, CLR + VR + W0 / 2 + EPS); mark_seg(NR, ax, ay, ax, ay, CLR + 2 * VR + EPS); }
    }
  }
  for (int k = 0; k < mkN; k++) { int L = mkList[k] / N, c = mkList[k] % N; if (L < NR) occT[L][c] += delta; else occV[c] += delta; }
  // via-to-via spacing for every via, same net included (no overlapping drills)
  for (int k = 0; k < nt->npaths; k++) { Path *p = &nt->paths[k];
    for (int q = 0; q + 1 < p->n; q++) { int a = p->s[q], b = p->s[q + 1];
      if (a / N == b / N) continue;
      int c = a % N, ci = c % NX, cj = c / NX, R = (int)ceil((2 * VR + CLR) / G);
      for (int dj = -R; dj <= R; dj++) for (int di = -R; di <= R; di++) {
        if ((di * di + dj * dj) * G * G >= (2 * VR + CLR) * (2 * VR + CLR)) continue;
        if (di == 0 && dj == 0) continue;
        int ii = ci + di, jj = cj + dj; if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue;
        viaNear[jj * NX + ii] += delta; } } }
}

static float presFac = 0.5f, presGrow = 1.35f, presMax = 40, histInc = 0.4f;

/* ---- A* */
static float *gcost; static int *par, *stamp, *tree; static int curStamp = 0, treeStamp = 0;
static char *closed;
typedef struct { float f; int s; } HE;
static HE *heap; static int hn, hcap;
static void hpush(float f, int s) {
  if (hn == hcap) { hcap = hcap ? hcap * 2 : 1 << 16; heap = realloc(heap, sizeof(HE) * hcap); }
  int i = hn++;
  while (i > 0) { int p = (i - 1) / 2; if (heap[p].f <= f) break; heap[i] = heap[p]; i = p; }
  heap[i].f = f; heap[i].s = s;
}
static HE hpop(void) {
  HE top = heap[0], last = heap[--hn]; int i = 0;
  for (;;) { int l = 2 * i + 1, r = l + 1, m = i; float fm = last.f;
    if (l < hn && heap[l].f < fm) { m = l; fm = heap[l].f; }
    if (r < hn && heap[r].f < fm) { m = r; }
    if (m == i) break; heap[i] = heap[m]; i = m; }
  heap[i] = last; return top;
}

static int discN; static int discOff[4096][2];
static void make_disc(double rad) {
  discN = 0; int R = (int)ceil(rad / G);
  for (int dj = -R; dj <= R; dj++) for (int di = -R; di <= R; di++)
    if ((di * di + dj * dj) * G * G <= rad * rad && discN < 4096) { discOff[discN][0] = di; discOff[discN][1] = dj; discN++; }
}

#define PEN 6.0f
#define VIACOST 16.0f
static float INNERPEN = 0.15f, INNER1PEN = 1.5f;

/* returns -1 if blocked, else extra cost */
static inline int same_net(int f, int net) { return f == net || (aliasNet >= 0 && nets[net].goal && f == aliasNet); }
static inline float cellT(int r, int i, int j, int net, int soft) {
  float pen = 0;
  for (int k = 0; k < discN; k++) {
    int ii = i + discOff[k][0], jj = j + discOff[k][1];
    if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) return -1;
    int c = jj * NX + ii;
    int f = fixT[r][c]; if (f != FREE && !same_net(f, net)) return -1;
    int o = occT[r][c]; if (o > 0) { if (!soft) return -1; pen += presFac * o; }
  }
  return pen;
}
static inline float cellV(int c, int net, int soft) {
  if (ownVia && ownVia[c] >= 0 && same_net(ownVia[c], net)) return 0;      /* an existing via of this net: free layer change */
  int f = fixV[c]; if (f != FREE && !same_net(f, net)) return -1;
  if (viaNear[c] > 0) return -1;
  int o = occV[c]; if (o > 0) { if (!soft) return -1; return presFac * o * 3; }
  return 0;
}

static const int DI[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DJ[8] = {0, 0, 1, -1, 1, -1, 1, -1};

static int curPlane = -1;
#define PLANE_INSET 0.5
static int plane_ok(int n, int c) {
  if (goalCells && nets[n].goal && goalCells[c] == 2) return 1;      /* reached a main-GND via */
  double x = cx_(c % NX), y = cy_(c / NX); int in = 0;
  if (goalCells && nets[n].goal) in = goalCells[c];
  else
  for (int q = 0; q < nets[n].nrect && !in; q++) { double *R = nets[n].rect[q];
    if (x > R[0] + PLANE_INSET && x < R[2] - PLANE_INSET && y > R[1] + PLANE_INSET && y < R[3] - PLANE_INSET) in = 1; }
  if (!in) return 0;
  if (fixV[c] != FREE && !same_net(fixV[c], n)) return 0;
  if (occV[c] > 0) return 0;
  for (int r = 0; r < NR; r += 2) { int f = fixT[r][c]; if (f != FREE && !same_net(f, n)) return 0; if (occT[r][c] > 0) return 0; }
  return 1;
}

/* route from terminal t of net n to the current tree; window bbox; returns goal state or -1 */
static int astar(int n, Pt *t, double hx[], double hy[], int nh, int wi0, int wj0, int wi1, int wj1, int soft) {
  curStamp++; hn = 0;
  int ti = (int)lround((t->x - X0) / G), tj = (int)lround((t->y - Y0) / G);
  int tc = tj * NX + ti;
  for (int r = 0; r < NR; r++) if (t->mask & RMASK[r]) {
    int s = r * N + tc; stamp[s] = curStamp; gcost[s] = 0; par[s] = -1; closed[s] = 0;
    hpush(0, s);
  }
  long it = 0;
  while (hn) {
    HE e = hpop(); int s = e.s;
    if (closed[s]) continue; closed[s] = 1;
    if (tree[s] == treeStamp) return s;
    if (curPlane >= 0 && plane_ok(curPlane, s % N)) return s;
    if (++it > 6000000) return -1;
    int r = s / N, c = s % N, i = c % NX, j = c / NX;
    float g0 = gcost[s];
    for (int k = 0; k < 9 + NR + 4; k++) {
      int ns; float step;
      if (k < 8) {
        int ii = i + DI[k], jj = j + DJ[k];
        if (ii < wi0 || jj < wj0 || ii > wi1 || jj > wj1) continue;
        ns = r * N + jj * NX + ii;
        if (stamp[ns] == curStamp && closed[ns]) continue;
        if (tree[ns] == treeStamp) step = 0.01f;
        else { float x = cellT(r, ii, jj, n, soft); if (x < 0) continue; step = (k < 4 ? 1.0f : 1.4142f) + x + hist[r][ns - r * N]; }
        if (r == 1) step += INNERPEN; if (r == 3) step += INNER1PEN;
      } else if (k >= 9 && k < 9 + NR) {
        int r2 = k - 9; if (r2 == r) continue;
        ns = r2 * N + c;
        if (stamp[ns] == curStamp && closed[ns]) continue;
        float x = cellV(c, n, soft); if (x < 0) continue;
        float y = 0;
        if (tree[ns] != treeStamp) { y = cellT(r2, i, j, n, soft); if (y < 0) continue; }
        step = VIACOST + x + y;
      } else if (k >= 9 + NR) {
        if ((jumpNet != -2 && n != jumpNet) || r == 1 || r == 3) continue;
        int d = k - 9 - NR, dx = (d == 0) - (d == 1), dy = (d == 2) - (d == 3);
        int ii = i + dx * JL, jj = j + dy * JL;
        if (ii < wi0 || jj < wj0 || ii > wi1 || jj > wj1) continue;
        ns = r * N + jj * NX + ii;
        if (stamp[ns] == curStamp && closed[ns]) continue;
        int side = r == 0 ? 0 : 1, okj = 1; float pen = 0;
        // body (with 0.1 mm spacing) clear of every component body on that side
        { int mi = i + dx * JL / 2, mj = j + dy * JL / 2, ha = JL / 2 + 8, hc = 10;
          int i0 = mi - (dx ? ha : hc), i1 = mi + (dx ? ha : hc), j0 = mj - (dy ? ha : hc), j1 = mj + (dy ? ha : hc);
          if (jz_sum(side, i0, j0, i1, j1)) okj = 0; }
        // both pads (0.54 x 0.64) clear for this net
        for (int e = 0; e < 2 && okj; e++) { int pi = e ? ii : i, pj = e ? jj : j;
          for (int t = -5; t <= 5 && okj; t++) for (int u2 = -6; u2 <= 6 && okj; u2++) {
            int qi = pi + (dx ? t : u2), qj = pj + (dy ? t : u2);
            float x2 = cellT(r, qi, qj, n, soft); if (x2 < 0) okj = 0; else pen += x2; } }
        if (!okj) continue;
        step = JCOST + pen;
      } else continue;
      float ng = g0 + step;
      if (stamp[ns] != curStamp || ng < gcost[ns]) {
        stamp[ns] = curStamp; gcost[ns] = ng; par[ns] = s; closed[ns] = 0;
        int nc = ns % N; double x = cx_(nc % NX), y = cy_(nc / NX), h = 1e9;
        for (int q = 0; q < nh; q++) { double dx = fabs(x - hx[q]), dy = fabs(y - hy[q]); double o = (fmax(dx, dy) + 0.4142 * fmin(dx, dy)) / G; if (o < h) h = o; }
        hpush(ng + (float)h, ns);
      }
    }
  }
  return -1;
}

static int route_net(int n, int soft) {
  Net *nt = &nets[n];
  nt->npaths = 0; nt->paths = realloc(nt->paths, sizeof(Path) * (nt->np + 1));
  make_disc(nt->w > W0 + 1e-6 ? (nt->w - W0) / 2 + G * 0.71 : 1e-9);
  treeStamp++;
  int *conn = calloc(nt->np, sizeof(int));
  conn[0] = 1;
  if (nt->plane) {
    int ok2 = 1; curPlane = n;
    for (int a = 0; a < nt->np; a++) {
      Pt *t = &nt->p[a];
      if (__builtin_popcount(t->mask) > 1) continue;   /* existing plane via anchor: already on the plane */
      double hx[1] = {t->x}, hy[1] = {t->y};
      int goal = -1; double margins[3] = {2.0, 6.0, 30.0};
      for (int m = 0; m < 3 && goal < 0; m++) {
        int wi0 = (int)((t->x - margins[m] - X0) / G), wi1 = (int)((t->x + margins[m] - X0) / G), wj0 = (int)((t->y - margins[m] - Y0) / G), wj1 = (int)((t->y + margins[m] - Y0) / G);
        if (wi0 < 0) wi0 = 0; if (wj0 < 0) wj0 = 0; if (wi1 >= NX) wi1 = NX - 1; if (wj1 >= NY) wj1 = NY - 1;
        goal = astar(n, t, hx, hy, 0, wi0, wj0, wi1, wj1, soft);
      }
      if (goal < 0) { ok2 = 0; if (verbose) fprintf(stderr, "  plane term %d (%.2f,%.2f) failed\n", a, t->x, t->y); break; }
      int len = 0; for (int s = goal; s >= 0; s = par[s]) len++;
      int viaEnd = tree[goal] != treeStamp && !(goalCells && nets[n].goal && goalCells[goal % N] == 2);   /* existing via: no new one */
      Path *p = &nt->paths[nt->npaths++];
      p->n = len + viaEnd; p->s = malloc(sizeof(int) * p->n);
      { int q = len - 1; for (int s = goal; s >= 0; s = par[s]) p->s[q--] = s; }
      if (viaEnd) { int r = goal / N; p->s[len] = (r == 2 ? 0 : 2) * N + goal % N; }
      p->hasS = 1; p->sx = t->x; p->sy = t->y; p->hasE = 0;
      for (int q = 0; q < p->n; q++) tree[p->s[q]] = treeStamp;
    }
    curPlane = -1; free(conn);
    if (!ok2) { for (int k = 0; k < nt->npaths; k++) free(nt->paths[k].s); nt->npaths = 0; }
    return ok2;
  }
  {
    Pt *t = &nt->p[0]; int c = (int)lround((t->y - Y0) / G) * NX + (int)lround((t->x - X0) / G);
    for (int r = 0; r < NR; r++) if (t->mask & RMASK[r]) tree[r * N + c] = treeStamp;
  }
  int ok = 1;
  for (int done = 1; done < nt->np; done++) {
    // nearest unconnected terminal
    int best = -1; double bd = 1e18;
    for (int a = 0; a < nt->np; a++) if (!conn[a]) for (int b = 0; b < nt->np; b++) if (conn[b]) {
      double d = hypot(nt->p[a].x - nt->p[b].x, nt->p[a].y - nt->p[b].y); if (d < bd) { bd = d; best = a; } }
    double hx[64], hy[64]; int nh = 0;
    double mnx = nt->p[best].x, mxx = mnx, mny = nt->p[best].y, mxy = mny;
    for (int b = 0; b < nt->np && nh < 64; b++) if (conn[b]) { hx[nh] = nt->p[b].x; hy[nh] = nt->p[b].y; nh++;
      mnx = fmin(mnx, nt->p[b].x); mxx = fmax(mxx, nt->p[b].x); mny = fmin(mny, nt->p[b].y); mxy = fmax(mxy, nt->p[b].y); }
    int *cand = NULL, clen = 0, goal = -1;
    double margins[3] = {3.0, 8.0, 100.0};
    for (int m = 0; m < 3; m++) {
      double M = margins[m];
      int wi0 = (int)((mnx - M - X0) / G), wi1 = (int)((mxx + M - X0) / G), wj0 = (int)((mny - M - Y0) / G), wj1 = (int)((mxy + M - Y0) / G);
      if (wi0 < 0) wi0 = 0; if (wj0 < 0) wj0 = 0; if (wi1 >= NX) wi1 = NX - 1; if (wj1 >= NY) wj1 = NY - 1;
      int g2 = astar(n, &nt->p[best], hx, hy, nh, wi0, wj0, wi1, wj1, soft);
      if (g2 < 0) continue;
      int clash = 0, l2 = 0;
      for (int s2 = g2; s2 >= 0; s2 = par[s2]) { l2++; int r2 = s2 / N, c2 = s2 % N;
        if (tree[s2] == treeStamp) continue;
        if (occT[r2][c2] > 0) clash = 1;
        int pp = par[s2]; if (pp >= 0 && pp / N != r2 && occV[c2] > 0) clash = 1; }
      free(cand); cand = malloc(sizeof(int) * l2); clen = l2; goal = g2;
      { int q = l2 - 1; for (int s2 = g2; s2 >= 0; s2 = par[s2]) cand[q--] = s2; }
      if (!clash) break;
    }
    if (goal < 0) { ok = 0; if (verbose) fprintf(stderr, "  term %d (%.2f,%.2f) unreachable\n", best, nt->p[best].x, nt->p[best].y); break; }
    int len = clen;
    Path *p = &nt->paths[nt->npaths++];
    p->n = len; p->s = cand;
    p->hasS = 1; p->sx = nt->p[best].x; p->sy = nt->p[best].y;
    p->hasE = 0;
    int gc = goal % N;
    for (int b = 0; b < nt->np; b++) if (conn[b]) {
      int c = (int)lround((nt->p[b].y - Y0) / G) * NX + (int)lround((nt->p[b].x - X0) / G);
      if (c == gc && (nt->p[b].mask & RMASK[goal / N])) { p->hasE = 1; p->ex = nt->p[b].x; p->ey = nt->p[b].y; break; }
    }
    for (int q = 0; q < len; q++) tree[p->s[q]] = treeStamp;
    // the new terminal joins the tree on all its layers
    { Pt *t = &nt->p[best]; int c = (int)lround((t->y - Y0) / G) * NX + (int)lround((t->x - X0) / G);
      for (int r = 0; r < NR; r++) if (t->mask & RMASK[r]) tree[r * N + c] = treeStamp; }
    conn[best] = 1;
  }
  free(conn);
  if (!ok) { for (int k = 0; k < nt->npaths; k++) free(nt->paths[k].s); nt->npaths = 0; }
  return ok;
}

static int *cT[NR], *cV;
static int find_conflicts(int n, int *out) {
  for (int r = 0; r < NR; r++) for (int c = 0; c < N; c++) cT[r][c] = FREE;
  for (int c = 0; c < N; c++) cV[c] = FREE;
  commit_net(n, cT, cV, n);
  int k = 0;
  for (int m = 0; m < NN; m++) {
    if (m == n || !nets[m].routed) continue;
    Net *nt = &nets[m]; int hit = 0;
    int R = (int)ceil((nt->w - W0) / 2 / G);
    for (int a = 0; a < nt->npaths && !hit; a++) {
      Path *p = &nt->paths[a];
      for (int q = 0; q < p->n && !hit; q++) {
        int s = p->s[q], r = s / N, c = s % N;
        int isvia = (q + 1 < p->n && p->s[q + 1] / N != r) || (q > 0 && p->s[q - 1] / N != r);
        if (isvia && cV[c] == n) hit = 1;
        int i = c % NX, j = c / NX;
        for (int dj = -R; dj <= R && !hit; dj++) for (int di = -R; di <= R && !hit; di++) {
          int ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue;
          if (cT[r][jj * NX + ii] == n) hit = 1;
        }
      }
    }
    if (hit) out[k++] = m;
  }
  return k;
}

static void bump_hist(int n) {
  Net *nt = &nets[n];
  for (int a = 0; a < nt->npaths; a++) for (int q = 0; q < nt->paths[a].n; q++) {
    int s = nt->paths[a].s[q], r = s / N, c = s % N;
    if (dynT[r][c] != FREE && dynT[r][c] != n) hist[r][c] += 0.6f;
  }
}

static void write_out(const char *path) {
  FILE *o = fopen(path, "w");
  for (int n = 0; n < NN; n++) {
    Net *nt = &nets[n];
    fprintf(o, "NET %s %d %.4f %d\n", nt->name, nt->routed, nt->w, nt->routed ? nt->npaths : 0);
    if (!nt->routed) continue;
    for (int a = 0; a < nt->npaths; a++) {
      Path *p = &nt->paths[a];
      fprintf(o, "PATH %d %d %.5f %.5f %d %.5f %.5f\n", p->n, p->hasS, p->sx, p->sy, p->hasE, p->ex, p->ey);
      for (int q = 0; q < p->n; q++) { int s = p->s[q], c = s % N; fprintf(o, "%d %.4f %.4f\n", s / N, cx_(c % NX), cy_(c / NX)); }
    }
  }
  fclose(o);
}

static int load_snapshot(const char *path) {
  FILE *f = fopen(path, "r"); if (!f) return -1;
  char tag[16], name[64]; int ok, np; double w; int cnt = 0;
  while (fscanf(f, "%15s", tag) == 1) {
    if (strcmp(tag, "NET")) continue;
    if (fscanf(f, "%63s %d %lf %d", name, &ok, &w, &np) != 4) break;
    int n = -1; for (int k = 0; k < NN; k++) if (!strcmp(nets[k].name, name)) { n = k; break; }
    if (n < 0 || !ok) continue;
    Net *nt = &nets[n]; nt->paths = realloc(nt->paths, sizeof(Path) * (np + 1)); nt->npaths = np;
    for (int a = 0; a < np; a++) {
      Path *p = &nt->paths[a];
      if (fscanf(f, "%15s %d %d %lf %lf %d %lf %lf", tag, &p->n, &p->hasS, &p->sx, &p->sy, &p->hasE, &p->ex, &p->ey) != 8) return -2;
      p->s = malloc(sizeof(int) * p->n);
      for (int q = 0; q < p->n; q++) { int r; double x, y; if (fscanf(f, "%d %lf %lf", &r, &x, &y) != 3) return -3;
        p->s[q] = r * N + (int)lround((y - Y0) / G) * NX + (int)lround((x - X0) / G); }
    }
    nt->routed = 1; cnt++;
  }
  fclose(f); return cnt;
}
static Path *dup_paths(Net *nt) {
  Path *c = malloc(sizeof(Path) * (nt->npaths + 1));
  for (int a = 0; a < nt->npaths; a++) { c[a] = nt->paths[a]; c[a].s = malloc(sizeof(int) * c[a].n); memcpy(c[a].s, nt->paths[a].s, sizeof(int) * c[a].n); }
  return c;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: maze in.txt out.txt [maxIter] [order seed]\n"); return 1; }
  if (getenv("PRES0")) presFac = atof(getenv("PRES0")); if (getenv("PGROW")) presGrow = atof(getenv("PGROW")); if (getenv("PMAX")) presMax = atof(getenv("PMAX")); if (getenv("HINC")) histInc = atof(getenv("HINC"));
  if (getenv("INNERPEN")) INNERPEN = atof(getenv("INNERPEN"));
#ifdef HAS_INNER1
  if (getenv("INNER1PEN")) INNER1PEN = atof(getenv("INNER1PEN"));
#endif
  long maxIter = argc > 3 ? atol(argv[3]) : 4000; unsigned seed = argc > 4 ? atoi(argv[4]) : 0;
  FILE *f = fopen(argv[1], "r"); char tag[32];
  if (fscanf(f, "%31s %lf %lf %lf %lf", tag, &X0, &Y0, &X1, &Y1) != 5) return 2;
  NX = (int)lround((X1 - X0) / G) + 1; NY = (int)lround((Y1 - Y0) / G) + 1; N = NX * NY;
  if (fscanf(f, "%31s %d", tag, &NN) != 2) return 2;
  nets = calloc(NN, sizeof(Net));
  for (int n = 0; n < NN; n++) {
    if (fscanf(f, "%31s %63s %lf %d", tag, nets[n].name, &nets[n].w, &nets[n].np) != 4) return 3;
    nets[n].p = malloc(sizeof(Pt) * nets[n].np);
    for (int k = 0; k < nets[n].np; k++) if (fscanf(f, "%31s %lf %lf %d", tag, &nets[n].p[k].x, &nets[n].p[k].y, &nets[n].p[k].mask) != 4) return 4;
  }
  if (fscanf(f, "%31s %d", tag, &NO) != 2) return 5;
  obs = malloc(sizeof(Obs) * NO);
  for (int k = 0; k < NO; k++) { Obs *o = &obs[k];
    if (fscanf(f, "%31s %d %lf %lf %lf %lf %d %d %d", tag, &o->kind, &o->cx, &o->cy, &o->w, &o->h, &o->mask, &o->net, &o->pad) != 9) return 6; }
  int nf; if (fscanf(f, "%31s %d", tag, &nf) != 2) return 7;
  double (*forbid)[5] = malloc(sizeof(double) * 5 * (nf + 1)); int dummy;
  for (int k = 0; k < nf; k++) if (fscanf(f, "%31s %lf %lf %lf %lf %d", tag, &forbid[k][0], &forbid[k][1], &forbid[k][2], &forbid[k][3], &dummy) != 6) return 8; else forbid[k][4] = dummy;
  if (fscanf(f, "%31s %d", tag, &NS) != 2) return 9;
  segs = malloc(sizeof(Seg) * (NS + 1));
  for (int k = 0; k < NS; k++) { Seg *q = &segs[k];
    if (fscanf(f, "%31s %lf %lf %lf %lf %lf %d %d", tag, &q->ax, &q->ay, &q->bx, &q->by, &q->w, &q->mask, &q->net) != 8) return 10; }
  int npl = 0; if (fscanf(f, "%31s %d", tag, &npl) == 2) for (int k = 0; k < npl; k++) {
    int ni, nr; if (fscanf(f, "%31s %d %d", tag, &ni, &nr) != 3) return 11;
    nets[ni].plane = 1; nets[ni].nrect = nr;
    for (int q = 0; q < nr; q++) if (fscanf(f, "%31s %lf %lf %lf %lf", tag, &nets[ni].rect[q][0], &nets[ni].rect[q][1], &nets[ni].rect[q][2], &nets[ni].rect[q][3]) != 5) return 12;
  }
  jz[0] = calloc(N, 1); jz[1] = calloc(N, 1);
  { int nb; if (fscanf(f, "%31s %d", tag, &nb) == 2 && !strcmp(tag, "BODIES")) for (int k = 0; k < nb; k++) {
      int m; double x0, y0, x1, y1; if (fscanf(f, "%31s %d %lf %lf %lf %lf", tag, &m, &x0, &y0, &x1, &y1) != 6) break;
      int side = m == 8 ? 1 : 0;
      for (int j = (int)floor((y0 - Y0) / G); j <= (int)ceil((y1 - Y0) / G); j++) for (int i = (int)floor((x0 - X0) / G); i <= (int)ceil((x1 - X0) / G); i++)
        if (i >= 0 && j >= 0 && i < NX && j < NY) jz[side][j * NX + i] = 1; } }
  for (int sd = 0; sd < 2; sd++) { int W = NX + 1; jzS[sd] = calloc((size_t)W * (NY + 1), sizeof(int));
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) jzS[sd][(j + 1) * W + i + 1] = jz[sd][j * NX + i] + jzS[sd][j * W + i + 1] + jzS[sd][(j + 1) * W + i] - jzS[sd][j * W + i]; }
  fclose(f);

  for (int r = 0; r < NR; r++) { fixT[r] = malloc(sizeof(int) * N); dynT[r] = malloc(sizeof(int) * N); hist[r] = calloc(N, sizeof(float)); cT[r] = malloc(sizeof(int) * N); }
  fixV = malloc(sizeof(int) * N); dynV = malloc(sizeof(int) * N); cV = malloc(sizeof(int) * N);
  gcost = malloc(sizeof(float) * NR * N); par = malloc(sizeof(int) * NR * N);
  stamp = calloc(NR * N, sizeof(int)); tree = calloc(NR * N, sizeof(int)); closed = calloc(NR * N, 1);
  if (getenv("GOALFILE") && getenv("GOALNET")) {
    const char *gp = getenv("GOALNET"); size_t gl = strlen(gp);
    for (int n = 0; n < NN; n++) if (!strncmp(nets[n].name, gp, gl)) { if (goalNet < 0) goalNet = n; nets[n].plane = 1; nets[n].goal = 1; }
    if (goalNet >= 0) { goalCells = calloc(N, 1); FILE *gf = fopen(getenv("GOALFILE"), "r"); int gi, gj, cnt = 0;
      int gv; while (gf && fscanf(gf, "%d %d %d", &gi, &gj, &gv) == 3) if (gi >= 0 && gj >= 0 && gi < NX && gj < NY) { goalCells[gj * NX + gi] = (char)gv; cnt++; }
      if (gf) fclose(gf); nets[goalNet].plane = 1; fprintf(stderr, "goal net %s: %d cells\n", nets[goalNet].name, cnt); }
  }
  ownVia = malloc(sizeof(int) * N); for (int c = 0; c < N; c++) ownVia[c] = -1;
  build_fixed(nf, forbid);
  for (int r = 0; r < NR; r++) { occT[r] = calloc(N, sizeof(int)); mk[r] = calloc(N, sizeof(int)); }
  occV = calloc(N, sizeof(int)); mk[NR] = calloc(N, sizeof(int)); viaNear = calloc(N, sizeof(int));
  rebuild_dyn();

  // order: short nets first (half perimeter of terminal bbox), seed shuffles ties a little
  int *order = malloc(sizeof(int) * NN); double *key = malloc(sizeof(double) * NN);
  srand(seed);
  for (int n = 0; n < NN; n++) {
    double a = 1e9, b = -1e9, c = 1e9, d = -1e9;
    for (int k = 0; k < nets[n].np; k++) { a = fmin(a, nets[n].p[k].x); b = fmax(b, nets[n].p[k].x); c = fmin(c, nets[n].p[k].y); d = fmax(d, nets[n].p[k].y); }
    key[n] = (b - a) + (d - c) + (seed ? (rand() % 1000) / 500.0 : 0); order[n] = n;
  }
  for (int a = 0; a < NN; a++) for (int b = a + 1; b < NN; b++) if (key[order[b]] < key[order[a]]) { int t = order[a]; order[a] = order[b]; order[b] = t; }
  if (getenv("PRIORITY")) { char buf[1024]; strncpy(buf, getenv("PRIORITY"), 1023); buf[1023] = 0; int pos = 0;
    for (char *tk = strtok(buf, ","); tk; tk = strtok(NULL, ",")) for (int a = pos; a < NN; a++) if (!strcmp(nets[order[a]].name, tk)) {
      int t = order[a]; memmove(&order[pos + 1], &order[pos], sizeof(int) * (a - pos)); order[pos++] = t; break; } }
  if (maxIter < 0) {
    double qx = atof(argv[4]), qy = atof(argv[5]); int n = atoi(argv[6]);
    int ci = (int)lround((qx - X0) / G), cj = (int)lround((qy - Y0) / G);
    for (int r = 0; r <= NR; r++) { fprintf(stderr, "layer %d (net %d: . free/own, # foreign)\n", r, n);
      for (int j = cj + 36; j >= cj - 36; j -= 3) { for (int i = ci - 60; i <= ci + 60; i += 3) { if (i < 0 || j < 0 || i >= NX || j >= NY) { fputc(32, stderr); continue; } int c = j * NX + i; int v = r < NR ? fixT[r][c] : fixV[c];
        fputc(abs(i - ci) < 2 && abs(j - cj) < 2 ? '@' : (v == FREE ? '.' : v == n ? 'o' : '#'), stderr); } fputc('\n', stderr); } }
    return 0;
  }
  if (getenv("FINISH")) {
    int got = load_snapshot(getenv("FINISH"));
    if (getenv("ALIASNET")) for (int n = 0; n < NN; n++) if (!strcmp(nets[n].name, getenv("ALIASNET"))) aliasNet = n;
    for (int n = 0; n < NN; n++) if (nets[n].routed) {
      if (n == aliasNet) commit_net(n, fixT, fixV, n); else occ_apply(n, +1); }
    fprintf(stderr, "finisher: loaded %d routed nets (alias %d)\n", got, aliasNet);
    if (getenv("DIAG")) { verbose = 1; jumpNet = getenv("JUMP") ? -2 : -1;
      for (int u = 0; u < NN; u++) if (!nets[u].routed) { fprintf(stderr, "%s (%d terminals):\n", nets[u].name, nets[u].np);
        for (int k = 0; k < nets[u].np; k++) fprintf(stderr, "   t%d %.2f %.2f mask %d\n", k, nets[u].p[k].x, nets[u].p[k].y, nets[u].p[k].mask);
        int ok = route_net(u, 0); fprintf(stderr, "  hard route: %s\n", ok ? "OK" : "fail"); }
      return 0; }
    int *vict = malloc(sizeof(int) * NN); presFac = getenv("FPRES") ? atof(getenv("FPRES")) : 30;
    int passes = getenv("FPASSES") ? atoi(getenv("FPASSES")) : 40; srand(seed + 1);
    for (int pass = 0; pass < passes; pass++) {
      int left = 0; for (int n = 0; n < NN; n++) left += !nets[n].routed;
      if (!left) break;
      int improved = 0;
      for (int u = 0; u < NN; u++) {
        if (nets[u].routed) continue;
        presFac = 5 + rand() % 60;
        jumpNet = getenv("JUMP") ? -2 : -1;
        if (route_net(u, 0)) { nets[u].routed = 1; improved++;
          if (aliasNet >= 0 && nets[u].goal) commit_net(u, fixT, fixV, aliasNet); else occ_apply(u, +1);
          fprintf(stderr, "  %s routed hard%s\n", nets[u].name, jumpNet >= 0 ? "" : ""); continue; }
        if (!route_net(u, 1)) { fprintf(stderr, "  %s: soft route failed\n", nets[u].name); continue; }
        // victims: routed nets whose copper the new route touches
        occ_apply(u, +1);
        int nv = 0;
        for (int m = 0; m < NN; m++) {
          if (m == u || !nets[m].routed) continue;
          if (aliasNet >= 0 && (nets[m].goal || m == aliasNet)) continue;   /* frozen GND copper */
          int hit = 0; Net *nt = &nets[m];
          for (int a = 0; a < nt->npaths && !hit; a++) for (int q = 0; q < nt->paths[a].n && !hit; q++) {
            int s2 = nt->paths[a].s[q], r = s2 / N, c = s2 % N;
            int isvia = (q + 1 < nt->paths[a].n && nt->paths[a].s[q + 1] / N != r) || (q > 0 && nt->paths[a].s[q - 1] / N != r);
            if (occT[r][c] > 1 || (isvia && occV[c] > 1)) hit = 1; }
          if (hit) vict[nv++] = m;
        }
        fprintf(stderr, "  %s: %d victims:", nets[u].name, nv); for (int k = 0; k < nv; k++) fprintf(stderr, " %s(%d)", nets[vict[k]].name, nets[vict[k]].np); fprintf(stderr, "\n");
        if (nv > (getenv("FVCAP") ? atoi(getenv("FVCAP")) : 6)) { occ_apply(u, -1); for (int a = 0; a < nets[u].npaths; a++) free(nets[u].paths[a].s); nets[u].npaths = 0; continue; }
        // save victims, rip them, keep u, hard-route victims back
        Path **sv = malloc(sizeof(Path *) * nv); int *svn = malloc(sizeof(int) * nv);
        for (int k = 0; k < nv; k++) { int m = vict[k]; sv[k] = dup_paths(&nets[m]); svn[k] = nets[m].npaths; occ_apply(m, -1); nets[m].routed = 0; }
        nets[u].routed = 1;
        int okc = 0;
        for (int k = 0; k < nv; k++) { int m = vict[k]; if (route_net(m, 0)) { nets[m].routed = 1; occ_apply(m, +1); okc++; } }
        if (okc < nv) {
          // local negotiation among u + victims
          int S[64]; int ns = 0; S[ns++] = u; for (int k = 0; k < nv && ns < 64; k++) S[ns++] = vict[k];
          int svx[64], svpn[64], nsv = 0; Path *svp[64];
          float pf = 2; int fpf = getenv("FPF") ? atoi(getenv("FPF")) : 20, solved = 0;
          for (int it = 0; it < fpf && !solved; it++) {
            presFac = pf; int bad = 0;
            for (int k = 0; k < ns; k++) { int m = S[k];
              if (nets[m].routed) { occ_apply(m, -1); nets[m].routed = 0; }
              if (route_net(m, 1)) { nets[m].routed = 1; occ_apply(m, +1); } else { bad = 1; } }
            if (bad) break;
            int nc = 0;
            for (int k = 0; k < ns; k++) { Net *nt = &nets[S[k]];
              for (int a = 0; a < nt->npaths; a++) for (int q = 0; q < nt->paths[a].n; q++) {
                int s2 = nt->paths[a].s[q], r = s2 / N, c = s2 % N;
                int isvia = (q + 1 < nt->paths[a].n && nt->paths[a].s[q + 1] / N != r) || (q > 0 && nt->paths[a].s[q - 1] / N != r);
                if (occT[r][c] > 1 || (isvia && occV[c] > 1)) { nc++; hist[r][c] += 0.5f; } } }
            // pull in outside nets that are now in conflict
            char inS[4096] = {0}; for (int k = 0; k < ns; k++) inS[S[k]] = 1;
            for (int m = 0; m < NN && ns < 64; m++) { if (inS[m] || !nets[m].routed) continue; Net *nt = &nets[m]; int hit = 0;
              for (int a = 0; a < nt->npaths && !hit; a++) for (int q = 0; q < nt->paths[a].n && !hit; q++) {
                int s2 = nt->paths[a].s[q], r = s2 / N, c = s2 % N;
                int isvia = (q + 1 < nt->paths[a].n && nt->paths[a].s[q + 1] / N != r) || (q > 0 && nt->paths[a].s[q - 1] / N != r);
                if (occT[r][c] > 1 || (isvia && occV[c] > 1)) hit = 1; }
              if (hit) { if (nsv < 64) { svx[nsv] = m; svp[nsv] = dup_paths(nt); svpn[nsv] = nt->npaths; nsv++; } S[ns++] = m; nc++; } }
            if (nc == 0) solved = 1;
            pf *= 1.5f; if (pf > 80) pf = 80;
          }
          if (solved) { okc = nv; for (int k = 0; k < nsv; k++) { for (int a = 0; a < svpn[k]; a++) free(svp[k][a].s); free(svp[k]); } }
          else for (int k = 0; k < nsv; k++) { int m = svx[k]; if (nets[m].routed) occ_apply(m, -1); for (int a = 0; a < nets[m].npaths; a++) free(nets[m].paths[a].s);
            nets[m].paths = svp[k]; nets[m].npaths = svpn[k]; nets[m].routed = 1; occ_apply(m, +1); }
        }
        if (okc == nv) {
          improved++; fprintf(stderr, "  pass %d: %s routed (moved %d)\n", pass, nets[u].name, nv);
          if (aliasNet >= 0 && nets[u].goal && nets[u].routed) { occ_apply(u, -1); commit_net(u, fixT, fixV, aliasNet); }
          for (int k = 0; k < nv; k++) { for (int a = 0; a < svn[k]; a++) free(sv[k][a].s); free(sv[k]); }
        } else {
          // revert
          for (int k = 0; k < nv; k++) { int m = vict[k]; if (nets[m].routed) { occ_apply(m, -1); } for (int a = 0; a < nets[m].npaths; a++) free(nets[m].paths[a].s);
            nets[m].paths = sv[k]; nets[m].npaths = svn[k]; nets[m].routed = 1; occ_apply(m, +1); }
          if (nets[u].routed) occ_apply(u, -1); nets[u].routed = 0; for (int a = 0; a < nets[u].npaths; a++) free(nets[u].paths[a].s); nets[u].npaths = 0;
          // remember the contested cells so the next attempt goes elsewhere
          for (int k = 0; k < nv; k++) { Net *nt = &nets[vict[k]]; for (int a = 0; a < nt->npaths; a++) for (int q = 0; q < nt->paths[a].n; q++) { int s2 = nt->paths[a].s[q]; hist[s2 / N][s2 % N] += 0.3f; } }
        }
        free(sv); free(svn);
      }
      int nr3 = 0; for (int n = 0; n < NN; n++) nr3 += nets[n].routed;
      fprintf(stderr, "finisher pass %d: routed %d/%d (+%d)\n", pass, nr3, NN, improved);
      write_out(argv[2]);
    }
    return 0;
  }
  if (maxIter == 0) {
    verbose = 1;
    int bad = 0;
    for (int n = 0; n < NN; n++) if (!route_net(n, 0)) { bad++; fprintf(stderr, "ALONE-FAIL %s np=%d\n", nets[n].name, nets[n].np); }
    fprintf(stderr, "alone fails: %d\n", bad); return 0;
  }
  char *conf = calloc(NN, 1), *locked = calloc(NN, 1); time_t t0 = time(NULL);
  int seeded = 0;
  if (getenv("SEED_SNAPSHOT")) {   /* start the negotiation from a saved solution */
    int got = load_snapshot(getenv("SEED_SNAPSHOT")); seeded = 1;
    if (getenv("ALIASNET")) for (int n = 0; n < NN; n++) if (!strcmp(nets[n].name, getenv("ALIASNET"))) aliasNet = n;
    for (int n = 0; n < NN; n++) if (nets[n].routed) {
      if (n == aliasNet) { commit_net(n, fixT, fixV, n); locked[n] = 1; } else occ_apply(n, +1); }
    fprintf(stderr, "seeded from snapshot: %d routed (alias %d)\n", got, aliasNet);
  }
  int rounds = getenv("ROUNDS") ? atoi(getenv("ROUNDS")) : 6;
  float pres0 = presFac; (void)pres0;
  Net *best = calloc(NN, sizeof(Net)); int bestN = -1;
  for (int round = 1; round <= rounds; round++) {
    if (round == 1 && !seeded) for (int n = 0; n < NN; n++) conf[n] = 1; else for (int n = 0; n < NN; n++) conf[n] = !nets[n].routed;
    for (long it = 1; it <= maxIter; it++) {
      int rr = 0;
      for (int k = 0; k < NN; k++) {
        int n = order[k];
        if (locked[n] || nets[n].failed || (!conf[n] && nets[n].routed && it % 6 != 0)) continue;
        if (nets[n].routed) { occ_apply(n, -1); nets[n].routed = 0; }
        if (route_net(n, 1)) { nets[n].routed = 1; occ_apply(n, +1); rr++; }
        else { nets[n].failed = 1; fprintf(stderr, "FAIL %s\n", nets[n].name); }
      }
      int nc = 0;
      for (int n = 0; n < NN; n++) {
        conf[n] = 0; if (!nets[n].routed || locked[n]) continue;
        Net *nt = &nets[n];
        for (int a2 = 0; a2 < nt->npaths; a2++) { Path *p = &nt->paths[a2];
          for (int q = 0; q < p->n; q++) {
            int s2 = p->s[q], r = s2 / N, c = s2 % N;
            int isvia = (q + 1 < p->n && p->s[q + 1] / N != r) || (q > 0 && p->s[q - 1] / N != r);
            if (occT[r][c] > 1 || (isvia && occV[c] > 1)) { conf[n] = 1; hist[r][c] += histInc; }
          } }
        nc += conf[n];
      }
      fprintf(stderr, "[%lds] round %d it %ld rerouted %d conflicted nets %d pres %.2f\n", (long)(time(NULL) - t0), round, it, rr, nc, presFac);
      if (nc == 0) break;
      presFac *= presGrow; if (presFac > presMax) presFac = presMax;
    }
    // cleanup: rip conflicted nets, re-route them one by one with hard rules
    int ripped = 0, back = 0;
    for (int n = 0; n < NN; n++) if (conf[n] && nets[n].routed) { occ_apply(n, -1); nets[n].routed = 0; ripped++; }
    for (int k = 0; k < NN; k++) { int n = order[k];
      if (locked[n] || nets[n].routed || nets[n].failed) continue;
      if (route_net(n, 0)) { nets[n].routed = 1; occ_apply(n, +1); back++; } }
    int nr2 = 0; for (int n = 0; n < NN; n++) nr2 += nets[n].routed;
    if (nr2 > bestN) {
      bestN = nr2;
      { char tmp[512]; snprintf(tmp, sizeof tmp, "%s.best", argv[2]); write_out(tmp); }
      for (int n = 0; n < NN; n++) {
        for (int a2 = 0; a2 < best[n].npaths; a2++) free(best[n].paths[a2].s);
        free(best[n].paths); best[n].paths = NULL; best[n].npaths = 0; best[n].routed = nets[n].routed;
        if (!nets[n].routed) continue;
        best[n].npaths = nets[n].npaths; best[n].paths = malloc(sizeof(Path) * (nets[n].npaths + 1));
        for (int a2 = 0; a2 < nets[n].npaths; a2++) { best[n].paths[a2] = nets[n].paths[a2];
          best[n].paths[a2].s = malloc(sizeof(int) * nets[n].paths[a2].n); memcpy(best[n].paths[a2].s, nets[n].paths[a2].s, sizeof(int) * nets[n].paths[a2].n); }
      }
    }
    int left = NN - nr2;
    for (int n = 0; n < NN; n++) nets[n].failed = 0;
    fprintf(stderr, "[%lds] round %d: ripped %d, hard-rerouted %d, clean %d/%d (best %d)\n", (long)(time(NULL) - t0), round, ripped, back, nr2, NN, bestN);
    if (left == 0) break;
  }
  // output the best clean snapshot
  for (int n = 0; n < NN; n++) { nets[n].routed = best[n].routed; nets[n].npaths = best[n].npaths; nets[n].paths = best[n].paths; }
  int nr = 0; for (int m = 0; m < NN; m++) nr += nets[m].routed;
  fprintf(stderr, "done: routed %d/%d\n", nr, NN);
  for (int m = 0; m < NN; m++) if (!nets[m].routed) fprintf(stderr, "UNROUTED %s\n", nets[m].name);

  write_out(argv[2]);
  return 0;
}
