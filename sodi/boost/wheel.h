#ifndef S8_WHEEL_H
#define S8_WHEEL_H
#include "winmini.h"
typedef struct { DWORD a; WORD b,c; BYTE d[8]; } S8Guid;
typedef struct { long axis[8]; DWORD pov[4]; BYTE button[32]; } S8Joystick;
typedef struct { void *input,*device; DWORD product; char name[260]; } S8Wheel;
int s8_wheel_open(S8Wheel*,HANDLE,DWORD);
int s8_wheel_sample(S8Wheel*,S8Joystick*);
void s8_wheel_close(S8Wheel*);
float s8_wheel_throttle(const S8Joystick*,int,int);
#endif
