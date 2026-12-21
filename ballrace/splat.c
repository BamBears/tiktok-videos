// Antialiased solid discs blended into a BGRA buffer, clipped to a rect.
#include <stdint.h>
#include <math.h>
#include <stddef.h>
void splat(uint8_t *buf, int W, int H, const float *xy, int n, float r,
           int cb, int cg, int cr, int x0, int y0, int x1, int y1){
  float rr = r + 0.5f;
  for (int i = 0; i < n; i++) {
    float cx = xy[2*i], cy = xy[2*i+1];
    int ax = (int)floorf(cx - rr), bx = (int)ceilf(cx + rr), ay = (int)floorf(cy - rr), by = (int)ceilf(cy + rr);
    if (ax < x0) ax = x0; if (ay < y0) ay = y0; if (bx > x1) bx = x1; if (by > y1) by = y1;
    for (int y = ay; y < by; y++) {
      float dy = y + 0.5f - cy; uint8_t *row = buf + ((size_t)y * W) * 4;
      for (int x = ax; x < bx; x++) {
        float dx = x + 0.5f - cx, d = sqrtf(dx*dx + dy*dy);
        float a = rr - d; if (a <= 0) continue; if (a > 1) a = 1;
        uint8_t *p = row + x * 4;
        p[0] = (uint8_t)(p[0] + (cb - p[0]) * a + 0.5f);
        p[1] = (uint8_t)(p[1] + (cg - p[1]) * a + 0.5f);
        p[2] = (uint8_t)(p[2] + (cr - p[2]) * a + 0.5f);
      }
    }
  }
}
