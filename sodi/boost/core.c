#include "core.h"
#include "curves.h"

static double clamp(double x, double lo, double hi) { return x < lo ? lo : x > hi ? hi : x; }
void s8_init(S8State *s, int selected) {
    s->remaining = S8_BUDGET;
    s->last_time = -1;
    s->last_lap = -1;
    s->running = 0;
    s->selected = selected;
    s->held = 0;
}
void s8_running(S8State *s, int running) {
    s->running = running;
    s->held = 0;
    s->last_time = -1; /* pause/resume never recharges the pool */
}
void s8_lap(S8State *s, int lap) {
    if (s->selected && s->running && lap > s->last_lap) {
        s->remaining = S8_BUDGET;
        s->last_lap = lap;
    }
}
void s8_tick(S8State *s, double time) {
    double dt = time - s->last_time;
    if (s->selected && s->running && s->last_time >= 0 && dt > 0 && s->held) {
        s->remaining = clamp(s->remaining - dt, 0, S8_BUDGET);
        if(s->remaining < 0.0000001)s->remaining=0;
    }
    s->last_time = time;
}
double s8_interp(const float (*p)[2], int n, double x) {
    int l = 0, r = n-1;
    double t,h,m0,m1,y0,y1;
    if (x <= p[0][0]) return p[0][1];
    if (x >= p[r][0]) return p[r][1];
    while (r-l > 1) { int m=(l+r)/2; if(p[m][0] < x) l=m; else r=m; }
    h = p[r][0]-p[l][0]; t = (x-p[l][0])/h; y0=p[l][1]; y1=p[r][1];
    m0=(p[r][1]-p[l ? l-1 : l][1])/(p[r][0]-p[l ? l-1 : l][0]);
    m1=(p[r+1 < n ? r+1 : r][1]-p[l][1])/(p[r+1 < n ? r+1 : r][0]-p[l][0]);
    return (2*t*t*t-3*t*t+1)*y0 + (t*t*t-2*t*t+t)*h*m0
         + (-2*t*t*t+3*t*t)*y1 + (t*t*t-t*t)*h*m1;
}
double s8_throttle(S8State *s, double raw, double rpm, int held) {
    double n, base, full, lift, target;
    raw=clamp(raw,0,1);
    s->held = held && s->selected && s->running;
    if (!s->selected || !s->running) return raw; /* other karts / calibration */
    if(s->held && s->remaining > 0) return raw;
    n=clamp(rpm/60,0,S8_RPM_LIMIT/60.0);
    base=s8_interp(s8_base,S8_NBASE,n);
    full=s8_interp(s8_full,S8_NFULL,n);
    lift=s8_interp(s8_lift,S8_NLIFT,n);
    target=base;
    /* Preserve EXACTLY the original partial-throttle and lift-off torque.
       A constant 1/1.3 throttle multiplier would overdo engine braking. */
    return clamp(raw*(target-lift)/(full-lift),0,1);
}
