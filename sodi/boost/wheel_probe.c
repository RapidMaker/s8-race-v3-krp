/* Own hidden window solely for a nonexclusive DirectInput read; no UI control. */
#include "wheel.h"
int _fltused=0;
API HANDLE CreateWindowExA(DWORD,const char*,const char*,DWORD,int,int,int,int,HANDLE,HANDLE,HMODULE,void*);
API BOOL DestroyWindow(HANDLE);
API HANDLE GetStdHandle(DWORD);
API BOOL WriteFile(HANDLE,const void*,DWORD,DWORD*,void*);
API void ExitProcess(unsigned int);
API void Sleep(DWORD);
API int PeekMessageA(void*,HANDLE,unsigned int,unsigned int,unsigned int);
API BOOL TranslateMessage(const void*);
API long long DispatchMessageA(const void*);
static void say(const char *s){DWORD n=0,w;while(s[n])n++;WriteFile(GetStdHandle((DWORD)-11),s,n,&w,0);}
static void number(long v){char b[32];int n=0,i;if(v<0){say("-");v=-v;}do{b[n++]=(char)('0'+v%10);v/=10;}while(v);for(i=0;i<n/2;i++){char c=b[i];b[i]=b[n-1-i];b[n-1-i]=c;}b[n]=0;say(b);}
void mainCRTStartup(void){
    S8Wheel wheel;S8Joystick state;HANDLE window;int i,j;long lo[8],hi[8];U64 message[6];
    zero(&wheel,sizeof(wheel));
    zero(&state,sizeof(state));state.axis[2]=65535;
    if(s8_wheel_throttle(&state,2,0)!=1 || s8_wheel_throttle(&state,5,0)!=0 || s8_wheel_throttle(&state,2,1)!=0 || s8_wheel_throttle(&state,8,0)!=0)ExitProcess(3);
    window=CreateWindowExA(0,"STATIC","S8 device probe",0,0,0,0,0,0,0,GetModuleHandleA(0),0);
    if(!s8_wheel_open(&wheel,window,0x0004346e)){say("MOZA: open failed\n");ExitProcess(1);}
    say("Device: ");say(wheel.name);say("\nAxes X,Y,Z,RX,RY,RZ,S0,S1 (0..65535):\n");
    for(i=0;i<8;i++){lo[i]=65535;hi[i]=0;}
    for(j=0;j<80;j++){
        while(PeekMessageA(message,0,0,0,1)){TranslateMessage(message);DispatchMessageA(message);}
        if(!s8_wheel_sample(&wheel,&state)){Sleep(25);continue;}
        for(i=0;i<8;i++){if(state.axis[i]<lo[i])lo[i]=state.axis[i];if(state.axis[i]>hi[i])hi[i]=state.axis[i];if(j==0){number(state.axis[i]);say(" ");}}
        Sleep(25);
    }
    say("\nRanges: ");for(i=0;i<8;i++){number(lo[i]);say("..");number(hi[i]);say(" ");}
    say("\nLast: ");for(i=0;i<8;i++){number(state.axis[i]);say(" ");}
    if(lo[0]>hi[0]){say("\nFAIL: no actual hardware report\n");ExitProcess(2);}
    say("\nPASS: nonexclusive read, pedal normalization; no FFB commands\n");s8_wheel_close(&wheel);DestroyWindow(window);ExitProcess(0);
}
