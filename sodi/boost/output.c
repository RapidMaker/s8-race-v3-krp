#include "winmini.h"
#include "krp_api.h"
#include "core.h"
#include "curves.h"
int _fltused=0;
static S8State state;
static void *lock;
static U64 input_tick;
static float rpm, expected, raw_input, mismatch_seconds;
static int input_ok, matched;
static SPluginQuad_t quads[20];
static HMODULE self;
static char status_path[512];
static U64 status_tick;
static float actual;
API HANDLE CreateFileA(const char*,DWORD,DWORD,void*,DWORD,DWORD,HANDLE);
API BOOL WriteFile(HANDLE,const void*,DWORD,DWORD*,void*);
API BOOL CloseHandle(HANDLE);
static char *number(char *p, U64 n) {
    char tmp[24];int i=0;
    do {tmp[i++]=(char)('0'+n%10);n/=10;} while(n);
    while(i)*p++=tmp[--i];return p;
}
/* Local diagnostics at 2 Hz; no network, no player identity, no physics writes.
   Readers retry incomplete files and reject stale tick_ms / process_id values. */
static void diagnostics(int force) {
    char buf[640],*p;HANDLE f;DWORD written;U64 now=GetTickCount64();int i;
    U64 values[14];
    if(!status_path[0] || (!force && now-status_tick<500))return;
    status_tick=now;
    values[0]=GetCurrentProcessId();values[1]=now;
    values[2]=state.selected;values[3]=state.running;
    values[4]=input_ok && now-input_tick<250;values[5]=state.held;
    values[6]=state.selected && state.running && state.held && state.remaining>0;
    values[7]=matched+1; /* 0 mismatch, 1 unknown, 2 matched */
    values[8]=(U64)(raw_input*1000+.5f);values[9]=(U64)(expected*1000+.5f);
    values[10]=(U64)(actual*1000+.5f);values[11]=(U64)(state.remaining*1000+.5);
    values[12]=(U64)rpm;values[13]=state.last_lap+1;
    strcopy(buf,"process_id,tick_ms,selected,running,input_valid,button,active,binding,raw_permille,expected_permille,actual_permille,remaining_ms,rpm,lap_plus_one\n");
    p=buf;while(*p)p++;
    for(i=0;i<14;i++){p=number(p,values[i]);*p++=i==13?'\n':',';}
    f=CreateFileA(status_path,0x40000000,3,0,2,0x80,0);
    if(f!=(HANDLE)(long long)-1){WriteFile(f,buf,(DWORD)(p-buf),&written,0);CloseHandle(f);}
}

BOOL DllMain(HMODULE h,DWORD reason,void *reserved) {(void)reserved;if(reason==1)self=h;return 1;}
EXP char *GetModID(void) {return "krp";}
EXP int GetModDataVersion(void) {return 6;}
EXP int GetInterfaceVersion(void) {return 9;}
EXP int Startup(char *save_path) {
    DWORD i,n;(void)save_path;s8_init(&state,0);
    n=GetModuleFileNameA(self,status_path,480);
    for(i=n;i>0;i--)if(status_path[i-1]=='\\' || status_path[i-1]=='/')break;
    strcopy(status_path+i,"s8_boost_status.csv");diagnostics(1);
    return 0; /* 100 Hz */
}
EXP void Shutdown(void) {}
EXP void EventInit(void *data,int size) {
    SPluginsKartEvent_t *e=data;
    AcquireSRWLockExclusive(&lock);
    s8_init(&state,size >= (int)sizeof(*e) && streq(e->m_szKartID,S8_KART_ID));
    rpm=0;actual=0;input_tick=0;input_ok=0;matched=0;mismatch_seconds=0;diagnostics(1);
    ReleaseSRWLockExclusive(&lock);
}
EXP void EventDeinit(void) {AcquireSRWLockExclusive(&lock);s8_init(&state,0);ReleaseSRWLockExclusive(&lock);}
EXP void RunInit(void *data,int size) {
    (void)data;(void)size;
    AcquireSRWLockExclusive(&lock);s8_init(&state,state.selected);matched=0;mismatch_seconds=0;ReleaseSRWLockExclusive(&lock);
}
EXP void RunDeinit(void) {AcquireSRWLockExclusive(&lock);s8_running(&state,0);ReleaseSRWLockExclusive(&lock);}
EXP void RunStart(void) {AcquireSRWLockExclusive(&lock);s8_running(&state,1);ReleaseSRWLockExclusive(&lock);}
EXP void RunStop(void) {AcquireSRWLockExclusive(&lock);s8_running(&state,0);diagnostics(1);ReleaseSRWLockExclusive(&lock);}
EXP void RunLap(void *data,int size) {
    SPluginsKartLap_t *lap=data;
    if(size < (int)sizeof(*lap))return;
    AcquireSRWLockExclusive(&lock);s8_lap(&state,lap->m_iLapNum);ReleaseSRWLockExclusive(&lock);
}
EXP void RunTelemetry(void *data,int size,float time,float position) {
    SPluginsKartData_t *d=data;
    double dt,err;
    (void)position;
    if(size < (int)sizeof(*d))return;
    AcquireSRWLockExclusive(&lock);
    rpm=(float)d->m_iRPM;
    actual=d->m_fInputThrottle;
    dt=state.last_time >= 0 ? time-state.last_time : 0;
    if(GetTickCount64()-input_tick > 250 || !input_ok)state.held=0;
    if(state.selected && state.running && raw_input>0.9f && !state.held && dt>0 && dt<0.2) {
        err=d->m_fInputThrottle-expected;if(err<0)err=-err;
        if(err>0.08) {mismatch_seconds+=(float)dt; if(mismatch_seconds>0.4f)matched=-1;}
        else {mismatch_seconds=0;matched=1;}
    }
    s8_tick(&state,time);
    diagnostics(0);
    ReleaseSRWLockExclusive(&lock);
}
/* Official input plugin calls this narrow API. No hooks or game memory patches. */
EXP float S8Throttle(float raw,int held,int valid) {
    float result;
    AcquireSRWLockExclusive(&lock);
    input_tick=GetTickCount64();input_ok=valid;raw_input=valid?raw:0;
    result=(float)s8_throttle(&state,raw_input,rpm,held && valid);
    expected=result;
    ReleaseSRWLockExclusive(&lock);
    return result;
}
EXP int S8OnTrack(void) {
    int running;
    AcquireSRWLockExclusive(&lock);running=state.running;ReleaseSRWLockExclusive(&lock);
    return running;
}
/* Read-only ABI for harness/status diagnostics. */
EXP void S8Snapshot(float *remaining,int *active,int *binding) {
    AcquireSRWLockExclusive(&lock);
    *remaining=(float)state.remaining;
    *active=state.selected && state.running && state.held && state.remaining>0;
    *binding=matched;
    ReleaseSRWLockExclusive(&lock);
}
EXP int DrawInit(int *ns,char **sprites,int *nf,char **fonts) {
    static char files[]="s8_boost/label.tga\0s8_boost/0.tga\0s8_boost/1.tga\0s8_boost/2.tga\0s8_boost/3.tga\0s8_boost/4.tga\0s8_boost/5.tga\0s8_boost/6.tga\0s8_boost/7.tga\0s8_boost/8.tga\0s8_boost/9.tga\0s8_boost/dot.tga\0s8_boost/setup.tga\0";
    *ns=13;*sprites=files;*nf=0;*fonts=0;return 0;
}
static void quad(int i,float x,float y,float w,float h,int sprite,DWORD color) {
    quads[i].m_aafPos[0][0]=x;quads[i].m_aafPos[0][1]=y;
    quads[i].m_aafPos[1][0]=x;quads[i].m_aafPos[1][1]=y+h;
    quads[i].m_aafPos[2][0]=x+w;quads[i].m_aafPos[2][1]=y+h;
    quads[i].m_aafPos[3][0]=x+w;quads[i].m_aafPos[3][1]=y;
    quads[i].m_iSprite=sprite;quads[i].m_ulColor=color;
}
EXP void Draw(int view,int *nq,void **pq,int *nt,void **pt) {
    float r;int active,binding,show,tenths,n=0,i;
    *nq=0;*nt=0;*pq=quads;*pt=0;
    AcquireSRWLockExclusive(&lock);
    show=view==0 && state.selected && state.running;
    r=(float)state.remaining;active=state.held && r>0;
    binding=input_ok && GetTickCount64()-input_tick < 250 && matched>=0;
    ReleaseSRWLockExclusive(&lock);
    if(!show)return;
    quad(n++,0.365f,0.07f,0.27f,0.062f,0,0xcc171a18);
    quad(n++,0.375f,0.075f,0.11f,0.025f,1,0xffffffff);
    tenths=(int)(r*10+0.999f);if(tenths>50)tenths=50;if(tenths<0)tenths=0;
    quad(n++,0.572f,0.075f,0.012f,0.025f,2+tenths/10,0xffffffff);
    quad(n++,0.585f,0.075f,0.008f,0.025f,12,0xffffffff);
    quad(n++,0.594f,0.075f,0.012f,0.025f,2+tenths%10,0xffffffff);
    quad(n++,0.375f,0.106f,0.25f,0.012f,0,0xff484848);
    quad(n++,0.375f,0.106f,0.25f*r/(float)S8_BUDGET,0.012f,0,
         !binding?0xff4545df:active?0xff51c8ee:0xff9fcb64);
    for(i=1;i<5;i++)quad(n++,0.375f+0.05f*i,0.106f,0.001f,0.012f,0,0xff171a18);
    if(!binding)quad(n++,0.375f,0.135f,0.25f,0.027f,13,0xffffffff);
    *nq=n;
}
