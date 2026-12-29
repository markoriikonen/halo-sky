/* Light of single raypaths through a hexagonal prism (or any subset of its prism faces) in plate or random orientation.
   gcc -O3 -march=native -o prism_sim prism_sim.c -lm
   prism_sim <0 plate|1 random> <light elevation, plate only> <half height, prism faces at distance 1> <faces, e.g. 345678 or 3568> <path, e.g. 3567> <parity of further basal reflections 0|1> <rays> <seed> <out.f64>
   The path names the prism faces (and the basal faces of entry and exit). Further basal reflections may come anywhere: 0 = none or an even number, 1 = an odd number.
   Each prism-face reflection may be total or partial. Unpolarised Fresnel, n = 1.31. Entry flux is per unit area of a beam, summed over orientations.
   Output: 720 bins of 0.25 degrees: light by angle from the light source (per solid angle for random orientation), then 720 bins by azimuth from the light source (plate). */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#ifndef NI
#define NI 1.31   /* other colours: gcc -DNI=1.3067 (red), -DNI=1.3170 (blue) */
#endif
typedef struct { double x, y, z; } V;
static uint64_t s0, s1;
static inline double U(void) { uint64_t a = s0, b = s1; s0 = b; a ^= a << 23; s1 = a ^ b ^ (a >> 17) ^ (b >> 26); return ((s1 + b) >> 11) * (1.0 / 9007199254740992.0); }
static inline double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V ax(V a, double k, V b) { V r = { a.x + k * b.x, a.y + k * b.y, a.z + k * b.z }; return r; }
static inline double refl(double ci, double n1, double n2) { double st = n1 / n2 * sqrt(1 - ci * ci); if (st >= 1) return 1; double ct = sqrt(1 - st * st), a = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct), b = (n1 * ct - n2 * ci) / (n1 * ct + n2 * ci); return 0.5 * (a * a + b * b); }
int main(int c_, char **v) {
    int rnd = atoi(v[1]); double h = atof(v[2]) * M_PI / 180, hd = atof(v[3]); const char *pres = v[4], *path = v[5]; int par = atoi(v[6]); long nr = atol(v[7]);
    s0 = 88172645463325252ULL + 7919ULL * atol(v[8]); s1 = 362436069362436069ULL ^ (s0 << 7); for (int i = 0; i < 50; i++) U();
    int L = strlen(path), p[16]; for (int i = 0; i < L; i++) p[i] = path[i] - '0';
    int on[9] = {0}; for (const char *q = pres; *q; q++) on[*q - '0'] = 1; on[1] = on[2] = 1;
    V n[9]; double d[9]; for (int k = 3; k < 9; k++) { double t = (k - 3) * M_PI / 3; n[k] = (V){ cos(t), sin(t), 0 }; d[k] = 1; } n[1] = (V){0,0,1}; n[2] = (V){0,0,-1}; d[1] = d[2] = hd;
    static double H[1440]; double R = 4, tot = 0;
    for (long r = 0; r < nr; r++) {
        double a = 2 * M_PI * U(), cz = rnd ? 2 * U() - 1 : sin(h), sz = sqrt(1 - cz * cz);
        V S = { sz * cos(a), sz * sin(a), cz }, D = { -S.x, -S.y, -S.z };            /* light source direction in the crystal frame */
        int f = p[0]; double ci = -dot(D, n[f]); if (ci <= 1e-9) continue;
        V P; double area;
        if (f < 3) { P = (V){ R * (2 * U() - 1), R * (2 * U() - 1), f == 1 ? hd : -hd }; area = 4 * R * R; }
        else { double w = R * (2 * U() - 1); P = (V){ n[f].x - w * n[f].y, n[f].y + w * n[f].x, hd * (2 * U() - 1) }; area = 4 * R * hd; }
        int in = 1; for (int k = 3; k < 9 && in; k++) if (on[k] && k != f && dot(P, n[k]) > d[k]) in = 0; if (!in) continue;
        double wt = ci * area * (1 - refl(ci, 1, NI)), k2 = 1 - (1 - ci * ci) / (NI * NI);
        V q = { D.x / NI, D.y / NI, D.z / NI }; q = ax(q, ci / NI - sqrt(k2), n[f]);
        int i = 1, ex = 0, ok = 0;
        for (int hit = 0; hit < 60; hit++) {
            double tb = 1e9; int g = 0; for (int k = 1; k < 9; k++) if (on[k]) { double e = dot(q, n[k]); if (e > 1e-12) { double t = (d[k] - dot(P, n[k])) / e; if (t < tb) { tb = t; g = k; } } }
            if (!g) break; P = ax(P, tb, q); double co = dot(q, n[g]), rf = refl(co, NI, 1);
            if (i == L - 1 && g == p[i] && (ex & 1) == par) { if (rf < 1) { double kk = 1 - NI * NI * (1 - co * co), w2 = wt * (1 - rf); V o = { NI * q.x, NI * q.y, NI * q.z }; o = ax(o, sqrt(kk) - NI * co, n[g]);
                    V s = { -o.x, -o.y, -o.z }; double ca = dot(s, S), th = acos(ca > 1 ? 1 : ca < -1 ? -1 : ca) * 180 / M_PI; int b = (int)(th * 4); if (b > 719) b = 719;
                    H[b] += rnd ? w2 / (2 * M_PI * (cos(b * M_PI / 720) - cos((b + 1) * M_PI / 720))) : w2; tot += w2;
                    double az = fabs(remainder(atan2(s.y, s.x) - a, 2 * M_PI)) * 180 / M_PI; b = (int)(az * 4); if (b > 719) b = 719; H[720 + b] += w2; }
                if (g > 2) { ok = 1; break; } }                                             /* a prism exit ends the path; a basal face may also reflect on */
            if (i < L - 1 && g == p[i] && g > 2) i++; else if (g < 3) ex++; else break;
            wt *= rf; q = ax(q, -2 * co, n[g]); if (wt < 1e-10) break;
        }
        (void)ok;
    }
    for (int i = 0; i < 1440; i++) H[i] /= nr;
    FILE *o = fopen(v[9], "wb"); fwrite(H, 8, 1440, o); fclose(o); printf("%.6g\n", tot / nr); return 0;
}
