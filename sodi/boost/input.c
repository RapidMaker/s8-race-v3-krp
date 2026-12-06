#include "winmini.h"
#include "krp_api.h"
#include "wheel.h"
int _fltused=0;
static HMODULE self;
static int mode,throttle_key=0x57,alternate_key=0x26,boost_key=0xa1,pad_index,pad_button=0x200;
static S8Wheel wheel;
static int wheel_axis=2,wheel_invert,wheel_button=0;
static DWORD wheel_product=0x0004346e;
static U64 wheel_retry;
typedef struct {WORD buttons;BYTE left,right;short lx,ly,rx,ry;} Pad;
typedef struct {DWORD packet;Pad pad;} PadState;
static DWORD (*pad_get)(DWORD,PadState*);
static float (*control)(float,int,int);
static int (*ontrack)(void);
static U64 calibration_begin,calibration_end;
static int calibration_key_down;
BOOL DllMain(HMODULE h,DWORD reason,void *reserved) {(void)reserved;if(reason==1)self=h;return 1;}
EXP int Version(void) {return 3;}
EXP int Startup(void) {
    WCHAR path[512],source[32];HMODULE pad;
    if(!sibling_path(self,path,512,L"s8_boost.ini")){mode=-1;return 0;}
    GetPrivateProfileStringW(L"input",L"source",L"keyboard",source,32,path);
    mode=weq(source,L"dinput")?2:weq(source,L"xinput")?1:weq(source,L"keyboard")?0:-1;
    throttle_key=(int)GetPrivateProfileIntW(L"input",L"throttle_key",0x57,path);
    alternate_key=(int)GetPrivateProfileIntW(L"input",L"alternate_key",0x26,path);
    boost_key=(int)GetPrivateProfileIntW(L"input",L"boost_key",0xa1,path);
    pad_index=(int)GetPrivateProfileIntW(L"input",L"pad_index",0,path);
    pad_button=(int)GetPrivateProfileIntW(L"input",L"pad_boost_mask",0x200,path);
    wheel_axis=(int)GetPrivateProfileIntW(L"input",L"wheel_axis",2,path);
    wheel_invert=(int)GetPrivateProfileIntW(L"input",L"wheel_invert",0,path);
    wheel_button=(int)GetPrivateProfileIntW(L"input",L"wheel_button",0,path);
    wheel_product=((GetPrivateProfileIntW(L"input",L"wheel_product_id",4,path)&65535u)<<16)
                 |(GetPrivateProfileIntW(L"input",L"wheel_vendor_id",13422,path)&65535u);
    if(mode==1) {
        pad=LoadLibraryA("xinput1_4.dll");if(!pad)pad=LoadLibraryA("xinput1_3.dll");
        if(!pad)pad=LoadLibraryA("xinput9_1_0.dll");
        if(pad)pad_get=(DWORD(*)(DWORD,PadState*))GetProcAddress(pad,"XInputGetState");
    }
    return 0;
}
/* Read-only diagnostics: verifies INI loading without a physical wheel attached. */
EXP void S8InputConfig(int *source,int *axis,int *button) {*source=mode;*axis=wheel_axis;*button=wheel_button;}
EXP void Shutdown(void) {s8_wheel_close(&wheel);}
EXP void Reset(void) {if(calibration_end>GetTickCount64())calibration_begin=GetTickCount64()+1500;}
EXP int GetNumControllers(void) {return 1;}
EXP int GetControllerInfo(int index,SControllerInfo_t *info) {
    if(index!=0)return 1;
    zero(info,sizeof(*info));
    strcopy(info->m_szName,"S8 Boost Throttle");
    strcopy(info->m_szUUID,"5294c971-464d-4c94-9582-225461836d83");
    info->m_iID=1;info->m_iNumAxis=1;
    info->m_aaiAxisRange[0][0]=0;info->m_aaiAxisRange[0][1]=32767;info->m_aaiAxisRange[0][2]=0;
    return 0;
}
EXP int GetControllerData(int id,SControllerData_t *data) {
    float raw=0,result=0;int held=0,valid=0,calkey;PadState p;S8Joystick w;HMODULE m;U64 now=GetTickCount64();
    if(id!=1)return 1;
    zero(data,sizeof(*data));data->m_aiPOV[0]=data->m_aiPOV[1]=65535;
    if(foreground()) {
        if(mode==2) {
            if(!wheel.device && now>=wheel_retry){
                s8_wheel_open(&wheel,GetForegroundWindow(),wheel_product);wheel_retry=now+1000;
            }
            if(s8_wheel_sample(&wheel,&w) && wheel_axis>=0 && wheel_axis<8 && wheel_button>=0 && wheel_button<32){
                raw=s8_wheel_throttle(&w,wheel_axis,wheel_invert);held=(w.button[wheel_button]&0x80)!=0;valid=1;
            }
        } else if(mode==1) {
            zero(&p,sizeof(p));
            if(pad_get && pad_get((DWORD)pad_index,&p)==0) {
                raw=p.pad.right/255.0f;held=(p.pad.buttons & pad_button)!=0;valid=1;
            }
        } else if(mode==0) {
            raw=((GetAsyncKeyState(throttle_key)&0x8000) || (alternate_key && (GetAsyncKeyState(alternate_key)&0x8000)))?1.0f:0.0f;
            held=(GetAsyncKeyState(boost_key)&0x8000)!=0;valid=1;
        }
    }
    if(!control) {
        m=GetModuleHandleA("s8_boost64.dlo");
        if(m) {
            control=(float(*)(float,int,int))GetProcAddress(m,"S8Throttle");
            ontrack=(int(*)(void))GetProcAddress(m,"S8OnTrack");
        }
    }
    if(control)result=control(raw,held,valid); /* missing output plugin -> zero throttle */
    /* F8 before clicking Throttle makes THIS virtual axis move without holding
       a real key/trigger that KRP might otherwise capture instead. Menu only. */
    calkey=foreground() && (GetAsyncKeyState(0x77)&0x8000)!=0;
    if(ontrack && !ontrack()) {
        if(calkey && !calibration_key_down) {
            if(calibration_end>now)calibration_end=0;
            else {calibration_begin=now+1500;calibration_end=now+20000;}
        }
        if(calibration_end>now)result=now>=calibration_begin && ((now-calibration_begin)/1000)%2==0?1.0f:0.0f;
    } else calibration_end=0;
    calibration_key_down=calkey;
    data->m_aiAxis[0]=(short)(result*32767.0f+0.5f);
    return 0;
}
