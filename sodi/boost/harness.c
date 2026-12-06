/* Exercises the real compiled DLL callbacks without driving or patching KRP. */
#include "winmini.h"
#include "krp_api.h"
int _fltused=0;
API void ExitProcess(unsigned int);
API HANDLE GetStdHandle(DWORD);
API BOOL WriteFile(HANDLE,const void*,DWORD,DWORD*,void*);
static void check(int ok,int code) {if(!ok)ExitProcess((unsigned)code);}
void mainCRTStartup(void) {
    HMODULE out=LoadLibraryA("s8_boost64.dlo"),in=LoadLibraryA("s8_boost64.dli");
    int (*start)(char*),(*version)(void),(*info)(int,SControllerInfo_t*);
    void (*event)(void*,int),(*init)(void*,int),(*run)(void),(*stop)(void),(*tick)(void*,int,float,float),(*lap)(void*,int);
    float (*throttle)(float,int,int);
    void (*snapshot)(float*,int*,int*);
    int (*draw_init)(int*,char**,int*,char**);
    void (*draw)(int,int*,void**,int*,void**);
    SPluginsKartEvent_t e;SPluginsKartData_t d;SPluginsKartLap_t l;SControllerInfo_t c;
    int active,binding,i;float r,v;DWORD written;
    check(out!=0 && in!=0,1);
#define LOAD(var,module,name,type) var=(type)GetProcAddress(module,name);check(var!=0,2)
    LOAD(start,out,"Startup",int(*)(char*));
    LOAD(version,in,"Version",int(*)(void));
    LOAD(info,in,"GetControllerInfo",int(*)(int,SControllerInfo_t*));
    LOAD(event,out,"EventInit",void(*)(void*,int));
    LOAD(init,out,"RunInit",void(*)(void*,int));
    LOAD(run,out,"RunStart",void(*)(void));
    LOAD(stop,out,"RunStop",void(*)(void));
    LOAD(tick,out,"RunTelemetry",void(*)(void*,int,float,float));
    LOAD(lap,out,"RunLap",void(*)(void*,int));
    LOAD(throttle,out,"S8Throttle",float(*)(float,int,int));
    LOAD(snapshot,out,"S8Snapshot",void(*)(float*,int*,int*));
    LOAD(draw_init,out,"DrawInit",int(*)(int*,char**,int*,char**));
    LOAD(draw,out,"Draw",void(*)(int,int*,void**,int*,void**));
    check(start(0)==0 && version()==3,3);
    check(info(0,&c)==0 && c.m_iNumAxis==1 && c.m_aaiAxisRange[0][1]==32767,4);
    zero(&e,sizeof(e));zero(&d,sizeof(d));zero(&l,sizeof(l));d.m_iRPM=2500;
    {
        int ns,nf;char *sprites,*fonts;
        check(draw_init(&ns,&sprites,&nf,&fonts)==0 && ns==13 && nf==0 && sprites!=0,15);
    }
    strcopy(e.m_szKartID,"s8_sodi_rsx2_plus");event(&e,sizeof(e));init(0,0);run();tick(&d,sizeof(d),0,0);
    v=throttle(1,0,1);check(v>0.75f && v<0.9f,5);
    /* A routed axis must match KRP telemetry; bypassing it must be detected. */
    d.m_fInputThrottle=v;
    for(i=1;i<=60;i++){throttle(1,0,1);tick(&d,sizeof(d),i*.01f,0);}
    snapshot(&r,&active,&binding);check(binding==1,22);
    d.m_fInputThrottle=1;
    for(i=61;i<=120;i++){throttle(1,0,1);tick(&d,sizeof(d),i*.01f,0);}
    snapshot(&r,&active,&binding);check(binding==-1,23);
    init(0,0);run();tick(&d,sizeof(d),0,0);
    {
        int nq,nt;void *q,*t;
        draw(0,&nq,&q,&nt,&t);check(nq>=7 && nt==0 && q!=0,16);
        draw(2,&nq,&q,&nt,&t);check(nq==0,17);
    }
    check(throttle(0,1,1)==0,6);
    for(i=1;i<=200;i++){throttle(1,1,1);tick(&d,sizeof(d),i*0.01f,0);}
    snapshot(&r,&active,&binding);check(r>2.99f && r<3.01f,7);
    stop();run();tick(&d,sizeof(d),100,0);snapshot(&r,&active,&binding);check(r>2.99f && r<3.01f,8);
    for(i=1;i<=310;i++){throttle(1,1,1);tick(&d,sizeof(d),100+i*0.01f,0);}
    snapshot(&r,&active,&binding);check(r==0 && !active,9);check(throttle(1,1,1)<0.9f,10);
    l.m_iLapNum=1;lap(&l,sizeof(l));snapshot(&r,&active,&binding);check(r==5,11);
    for(i=311;i<=410;i++){throttle(1,1,1);tick(&d,sizeof(d),100+i*0.01f,0);}
    lap(&l,sizeof(l));snapshot(&r,&active,&binding);check(r<4.01f && r>3.99f,12);
    /* Every completed lap restores the full pool, also a recorded invalid lap.
       Deplete it between crossings; a duplicate callback cannot give extra time. */
    for(i=2;i<=4;i++) {
        int j;float begin=200.0f+i*10;
        stop();run();tick(&d,sizeof(d),begin,0);
        l.m_iLapNum=i;l.m_iInvalid=(i==3);lap(&l,sizeof(l));
        snapshot(&r,&active,&binding);check(r==5,18);
        for(j=1;j<=501;j++){throttle(1,1,1);tick(&d,sizeof(d),begin+j*.01f,0);}
        snapshot(&r,&active,&binding);check(r==0,19);
        lap(&l,sizeof(l));snapshot(&r,&active,&binding);check(r==0,20);
    }
    l.m_iLapNum=5;l.m_iInvalid=0;lap(&l,sizeof(l));
    snapshot(&r,&active,&binding);check(r==5,21);
    strcopy(e.m_szKartID,"r_ekart");event(&e,sizeof(e));run();check(throttle(1,0,1)==1,13);
    check(throttle(1,1,0)==0,14);
    {
        static const char message[]="PASS: Win64 DLO/DLI callbacks, timer, pause, five lap resets, invalid lap, duplicate lap, throttle\n";
        WriteFile(GetStdHandle((DWORD)-11),message,sizeof(message)-1,&written,0);
    }
    ExitProcess(0);
}
