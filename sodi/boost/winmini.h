#ifndef S8_WINMINI_H
#define S8_WINMINI_H
/* Minimal Win64 API declarations, no dependency on a proprietary SDK. */
typedef unsigned long DWORD;
typedef unsigned short WORD;
typedef unsigned char BYTE;
typedef void *HANDLE;
typedef void *HMODULE;
typedef int BOOL;
typedef unsigned long long U64;
#define EXP __declspec(dllexport)
#define API __declspec(dllimport)
API U64 GetTickCount64(void);
API HMODULE GetModuleHandleA(const char*);
API HMODULE LoadLibraryA(const char*);
API void *GetProcAddress(HMODULE,const char*);
API DWORD GetModuleFileNameA(HMODULE,char*,DWORD);
API unsigned int GetPrivateProfileIntA(const char*,const char*,int,const char*);
API DWORD GetPrivateProfileStringA(const char*,const char*,const char*,char*,DWORD,const char*);
API short GetAsyncKeyState(int);
API HANDLE GetForegroundWindow(void);
API DWORD GetWindowThreadProcessId(HANDLE,DWORD*);
API DWORD GetCurrentProcessId(void);
API void AcquireSRWLockExclusive(void*);
API void ReleaseSRWLockExclusive(void*);
static void zero(void *p, unsigned long long n) { BYTE *q=p; while(n--) *q++=0; }
static void strcopy(char *to,const char *from) { while((*to++=*from++)){} }
static int streq(const char*a,const char*b) { while(*a && *a==*b){a++;b++;}return *a==*b; }
static int foreground(void) { DWORD pid=0;GetWindowThreadProcessId(GetForegroundWindow(),&pid);return pid==GetCurrentProcessId(); }
static void ini_path(HMODULE self,char *buf) {
    unsigned long i,n=GetModuleFileNameA(self,buf,500);
    for(i=n;i>0;i--) if(buf[i-1]=='\\' || buf[i-1]=='/') break;
    strcopy(buf+i,"s8_boost.ini");
}
#endif
