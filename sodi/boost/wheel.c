/* Authored, read-only DirectInput8 joystick adapter; Win64 ABI.
   NONEXCLUSIVE access. No FFB effects/commands, hooks or controller remapping.
   ABI references: Microsoft DirectInput8 docs; Wine include/dinput.h. */
#include "wheel.h"
typedef long HR;
typedef struct {DWORD size;S8Guid instance,product;DWORD type;char name[260],product_name[260];S8Guid ff;WORD usage_page,usage;} DeviceInfo;
typedef struct {const S8Guid *guid;DWORD offset,type,flags;} ObjectFormat;
typedef struct {DWORD size,object_size,flags,data_size,count;ObjectFormat *objects;} DataFormat;
typedef struct {DWORD size,header_size,object,how;long low,high;} Range;
static const S8Guid iid_input={0xbf798030,0x483a,0x4da2,{0xaa,0x99,0x5d,0x64,0xed,0x36,0x97,0}};
#define GUID(n) {n,0xc9f3,0x11cf,{0xbf,0xc7,0x44,0x45,0x53,0x54,0,0}}
static const S8Guid axes[8]={GUID(0xa36d02e0),GUID(0xa36d02e1),GUID(0xa36d02e2),GUID(0xa36d02f4),GUID(0xa36d02f5),GUID(0xa36d02e3),GUID(0xa36d02e4),GUID(0xa36d02e4)};
static const S8Guid pov_guid=GUID(0xa36d02f2);
static HMODULE dinput_module;
static void **vtable(void *o){return *(void***)o;}
static HR call0(void *o,int index){return ((HR(*)(void*))vtable(o)[index])(o);}
static int enumerate(const DeviceInfo *d,void *context){
    S8Wheel *w=context;
    if(d->product.a!=w->product)return 1;
    if(((HR(*)(void*,const S8Guid*,void**,void*))vtable(w->input)[3])(w->input,&d->instance,&w->device,0)<0)return 1;
    strcopy(w->name,d->name);return 0;
}
void s8_wheel_close(S8Wheel *w){
    if(w->device){call0(w->device,8);call0(w->device,2);w->device=0;}
    if(w->input){call0(w->input,2);w->input=0;}
}
int s8_wheel_open(S8Wheel *w,HANDLE window,DWORD product){
    HMODULE module;HR (*create)(HMODULE,DWORD,const S8Guid*,void**,void*);
    ObjectFormat objects[44];DataFormat format;int i;Range range;
    if(!window)return 0;
    s8_wheel_close(w);w->product=product;
    if(!dinput_module)dinput_module=LoadLibraryA("dinput8.dll");
    module=dinput_module;if(!module)return 0;
    create=(HR(*)(HMODULE,DWORD,const S8Guid*,void**,void*))GetProcAddress(module,"DirectInput8Create");
    if(!create || create(GetModuleHandleA(0),0x800,&iid_input,&w->input,0)<0)return 0;
    ((HR(*)(void*,DWORD,int(*)(const DeviceInfo*,void*),void*,DWORD))vtable(w->input)[4])(w->input,4,enumerate,w,1);
    if(!w->device)goto fail;
    for(i=0;i<44;i++){
        objects[i].flags=i<8?0x100:0;
        objects[i].guid=i<8?&axes[i]:i<12?&pov_guid:0;
        objects[i].offset=i<12?(DWORD)(i*4):(DWORD)(48+i-12);
        objects[i].type=0x80ffff00u|(i<8?3u:i<12?16u:12u);
    }
    format.size=sizeof(format);format.object_size=sizeof(objects[0]);format.flags=1;
    format.data_size=sizeof(S8Joystick);format.count=44;format.objects=objects;
    if(((HR(*)(void*,DataFormat*))vtable(w->device)[11])(w->device,&format)<0)goto fail;
    /* DISCL_NONEXCLUSIVE | DISCL_BACKGROUND; the plugin still gates by focus. */
    if(((HR(*)(void*,HANDLE,DWORD))vtable(w->device)[13])(w->device,window,10)<0)goto fail;
    for(i=0;i<8;i++){
        range.size=sizeof(range);range.header_size=16;range.object=i*4;range.how=1;range.low=0;range.high=65535;
        ((HR(*)(void*,const S8Guid*,Range*))vtable(w->device)[6])(w->device,(const S8Guid*)4,&range);
    }
    if(call0(w->device,7)<0)goto fail;
    return 1;
fail:s8_wheel_close(w);return 0;
}
int s8_wheel_sample(S8Wheel *w,S8Joystick *state){
    HR result;int i,neutral=1;
    zero(state,sizeof(*state));if(!w->device)return 0;
    call0(w->device,25);
    result=((HR(*)(void*,DWORD,void*))vtable(w->device)[9])(w->device,sizeof(*state),state);
    if(result<0){
        if(call0(w->device,7)<0){s8_wheel_close(w);return 0;}
        call0(w->device,25);
        result=((HR(*)(void*,DWORD,void*))vtable(w->device)[9])(w->device,sizeof(*state),state);
    }
    if(result<0){s8_wheel_close(w);return 0;}
    /* Wine's pre-report placeholder centres every axis. Never turn that into
       an unsolicited half-throttle before the first hardware report arrives. */
    for(i=0;i<8;i++)if(state->axis[i]!=32768)neutral=0;
    return !neutral;
}
float s8_wheel_throttle(const S8Joystick *state,int axis,int invert){
    float v;if(axis<0 || axis>7)return 0;
    v=state->axis[axis]/65535.0f;if(invert)v=1-v;
    return v<0?0:v>1?1:v;
}
