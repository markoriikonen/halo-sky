/* Sky maps of single raypaths from crystals spinning about a horizontal axis (classic or alternate Lowitz), all spin angles equally likely.
   gcc -O3 -march=native -o lowitz_sim lowitz_sim.c -lm
   lowitz_sim <0 classic|1 alternate> <light elevation> <height/diameter> <faces present, e.g. 345678> <prism+basal path, e.g. 1342> <extra basal reflections 0|1> <rays> <seed> <out.f32>
   The extra basal reflection may come at any place in the path. Unpolarised Fresnel, n = 1.31.
   Map: equidistant fisheye centred on the antisolar point, 0.5 degrees per pixel, 361 x 361, zenith side up; the map is made symmetric left-right. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define NI 1.31
#define M 361
typedef struct { double x, y, z; } V;
static uint64_t s0, s1;
static inline double U(void) { uint64_t a = s0, b = s1; s0 = b; a ^= a << 23; s1 = a ^ b ^ (a >> 17) ^ (b >> 26); return ((s1 + b) >> 11) * (1.0 / 9007199254740992.0); }
static inline double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V ax(V a, double k, V b) { V r = { a.x + k * b.x, a.y + k * b.y, a.z + k * b.z }; return r; }
static inline V cross(V a, V b) { V r = { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; return r; }
static inline double refl(double ci, double n1, double n2) { double st = n1 / n2 * sqrt(1 - ci * ci); if (st >= 1) return 1; double ct = sqrt(1 - st * st), a = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct), b = (n1 * ct - n2 * ci) / (n1 * ct + n2 * ci); return 0.5 * (a * a + b * b); }
static double map[M * M];
int main(int c_, char **v) {
    int alt = atoi(v[1]); double h = atof(v[2]) * M_PI / 180, hd = atof(v[3]); const char *pres = v[4], *path = v[5]; int extra = atoi(v[6]); long nr = atol(v[7]);
    s0 = 88172645463325252ULL + 7919ULL * atol(v[8]); s1 = 362436069362436069ULL ^ (s0 << 7); for (int i = 0; i < 50; i++) U();
    int L = strlen(path), p[16]; for (int i = 0; i < L; i++) p[i] = path[i] - '0';
    /* crystal in its own frame: c = z, face k has normal angle (k-3)*60 and distance 1; basal faces at +-hd */
    int on[9] = {0}; for (const char *q = pres; *q; q++) on[*q - '0'] = 1; on[1] = on[2] = 1;
    V n[9]; double d[9]; for (int k = 3; k < 9; k++) { double t = (k - 3) * M_PI / 3; n[k] = (V){ cos(t), sin(t), 0 }; d[k] = 1; } n[1] = (V){0,0,1}; n[2] = (V){0,0,-1}; d[1] = d[2] = hd;
    double R = 4;
    V sun = { cos(h), 0, sin(h) }, anti = { -sun.x, 0, -sun.z }, up = { -sin(h) * 1.0, 0, cos(h) }; /* up: the direction of the zenith seen from the antisolar point is (-sin h ... ) */
    up = (V){ -anti.z * anti.x, 0, 1 - anti.z * anti.z }; { double l = sqrt(dot(up, up)); up.x /= l; up.z /= l; }
    V side = cross(up, anti);
    double tot = 0;
    for (long r = 0; r < nr; r++) {
        double ph = 2 * M_PI * U(), rh = 2 * M_PI * U();
        V a = { cos(ph), sin(ph), 0 }, u = { -sin(ph), cos(ph), 0 }, c = { sin(rh) * u.x, sin(rh) * u.y, cos(rh) }, m = { cos(rh) * u.x, cos(rh) * u.y, -sin(rh) };
        V X = alt ? a : m, Y = alt ? m : a;                 /* face 3 normal, and the direction at 90 degrees to it */
        V D = { -dot(sun, X), -dot(sun, Y), -dot(sun, c) };  /* light direction in the crystal frame */
        int f = p[0]; double ci = -dot(D, n[f]); if (ci <= 1e-6) continue;
        /* random point of the entry face: rejection from a square around the face centre */
        V P; double area;
        if (f < 3) { P = (V){ R * (2 * U() - 1), R * (2 * U() - 1), f == 1 ? hd : -hd }; area = 4 * R * R; }
        else { double w = R * (2 * U() - 1); P = (V){ n[f].x - w * n[f].y, n[f].y + w * n[f].x, hd * (2 * U() - 1) }; area = 4 * R * hd; }
        int in = 1; for (int k = 3; k < 9 && in; k++) if (on[k] && k != f && dot(P, n[k]) > d[k]) in = 0; if (!in) continue;
        double wt = ci * area * (1 - refl(ci, 1, NI)), k2 = 1 - (1 - ci * ci) / (NI * NI);
        V q = { D.x / NI, D.y / NI, D.z / NI }; q = ax(q, ci / NI - sqrt(k2), n[f]);
        int i = 1, ex = 0, ok = 0;
        for (int hit = 0; hit < 12; hit++) {
            double tb = 1e9; int g = 0; for (int k = 1; k < 9; k++) if (on[k]) { double e = dot(q, n[k]); if (e > 1e-9) { double t = (d[k] - dot(P, n[k])) / e; if (t < tb) { tb = t; g = k; } } }
            if (!g) break; P = ax(P, tb, q); double co = dot(q, n[g]), rf = refl(co, NI, 1);
            if (i == L - 1 && g == p[i] && ex == extra) { if (rf >= 1) break; double kk = 1 - NI * NI * (1 - co * co); wt *= 1 - rf; q = (V){ NI * q.x, NI * q.y, NI * q.z }; q = ax(q, sqrt(kk) - NI * co, n[g]); ok = 1; break; }
            if (i < L - 1 && g == p[i]) i++; else if (g < 3 && ex < extra) ex++; else break;
            wt *= rf; q = ax(q, -2 * co, n[g]); if (wt < 1e-9) break;
        }
        if (!ok) continue;
        V s = { -(q.x * X.x + q.y * Y.x + q.z * c.x), -(q.x * X.y + q.y * Y.y + q.z * c.y), -(q.x * X.z + q.y * Y.z + q.z * c.z) };
        double ca = dot(s, anti), sx = dot(s, side), sy = dot(s, up), th = acos(ca > 1 ? 1 : ca < -1 ? -1 : ca) * 180 / M_PI, l = sqrt(sx * sx + sy * sy);
        tot += wt; if (th >= 90 || l < 1e-12) continue;
        double jac = th > 0.3 ? th * M_PI / 180 / sin(th * M_PI / 180) : 1;  /* to brightness per solid angle */
        double x = sx / l * th * 2, y = sy / l * th * 2; int iy = (int)floor(180 - y + 0.5), ix = (int)floor(180 + x + 0.5), jx = 360 - ix;
        if (ix >= 0 && ix < M && iy >= 0 && iy < M) { map[iy * M + ix] += wt * jac / 2; map[iy * M + jx] += wt * jac / 2; }
    }
    FILE *o = fopen(v[9], "wb"); for (int i = 0; i < M * M; i++) { float x = map[i] / nr * 1e6; fwrite(&x, 4, 1, o); } fclose(o);
    printf("%s extra %d total %.5g\n", path, extra, tot / nr); return 0;
}
