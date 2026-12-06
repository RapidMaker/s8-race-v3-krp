#ifndef S8_WINMINI_H
#define S8_WINMINI_H
/* Minimal Win64 API declarations, no dependency on a proprietary SDK. */
typedef unsigned long DWORD;
typedef unsigned short WORD;
typedef unsigned char BYTE;
typedef unsigned short WCHAR;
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
API DWORD GetModuleFileNameW(HMODULE,WCHAR*,DWORD);
API unsigned int GetPrivateProfileIntW(const WCHAR*,const WCHAR*,int,const WCHAR*);
API DWORD GetPrivateProfileStringW(const WCHAR*,const WCHAR*,const WCHAR*,WCHAR*,DWORD,const WCHAR*);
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
static int weq(const WCHAR*a,const WCHAR*b) {while(*a && *a==*b){a++;b++;}return *a==*b;}
static int sibling_path(HMODULE self,WCHAR *buf,DWORD cap,const WCHAR *name) {
    DWORD i,j=0,n=GetModuleFileNameW(self,buf,cap);
    if(!n || n>=cap){buf[0]=0;return 0;}
    for(i=n;i>0;i--) if(buf[i-1]=='\\' || buf[i-1]=='/') break;
    while(name[j]){if(i+j+1>=cap){buf[0]=0;return 0;}buf[i+j]=name[j];j++;}
    buf[i+j]=0;return 1;
}
#endif
