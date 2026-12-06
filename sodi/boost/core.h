#ifndef S8_CORE_H
#define S8_CORE_H
typedef struct {
    double remaining, last_time;
    int last_lap, running, selected, held;
} S8State;
void s8_init(S8State *s, int selected);
void s8_running(S8State *s, int running);
void s8_lap(S8State *s, int lap);
void s8_tick(S8State *s, double time);
double s8_interp(const float (*points)[2], int count, double x);
double s8_throttle(S8State *s, double raw, double rpm, int held);
#endif
