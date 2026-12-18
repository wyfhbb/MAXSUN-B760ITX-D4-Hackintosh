"""Test the actual C menu changes with mock firmware, without changing NVRAM."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 check-policy.py <patched OcBootstrap.c>")
text = Path(sys.argv[1]).read_text(encoding="utf-8")
declarations = text[text.index("#define LAST_OS_NAME"):text.index("STATIC\nEFI_STATUS\nOcShowMenuByOcEnter")]
boot_next = text[text.index("  // Capture this before OC"):text.index("  return EFI_SUCCESS;", text.index("  // Capture this before OC"))]
init = text[text.index("  // Preserve one-shot"):text.index("  Status = BootPickerViewInitialize")]
write = text[text.index("  // Explicit input"):text.index("  //\n  // There are reasons")]
shim = r"""
#include <stdlib.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <wchar.h>
#include <assert.h>
#include <string.h>
#define STATIC static
#define IN
#define CONST const
#define FALSE false
#define EFI_ERROR(s) ((s)!=0)
#define EFI_NOT_FOUND 14
#define EFI_VARIABLE_NON_VOLATILE 1
#define EFI_VARIABLE_BOOTSERVICE_ACCESS 2
#define EFI_VARIABLE_RUNTIME_ACCESS 4
#define OC_VENDOR_VARIABLE_GUID 100
#define OC_VENDOR_BOOT_NEXT_VARIABLE_NAME L"OCBtNext"
#define EFI_BOOT_NEXT_VARIABLE_NAME L"BootNext"
#define OC_BOOT_EXTERNAL_TOOL 128
#define OC_BOOT_APPLE_OS 2
#define StrCmp wcscmp
#define DEBUG(x)
typedef unsigned EFI_GUID, EFI_STATUS;
typedef size_t UINTN;
typedef uint8_t UINT8;
typedef uint16_t UINT16;
typedef bool BOOLEAN;
typedef struct {
  unsigned Type;
  const wchar_t *Name, *PathName;
  bool IsAppleInstaller, IsExternal, IsFolder, IsCdrom, IsCustom, IsBootEntryProtocol;
} OC_BOOT_ENTRY;
typedef struct { bool AllowSetDefault, CustomBootGuid; } Picker;
typedef struct { OC_BOOT_ENTRY *DefaultEntry; UINTN BootEntryCount; } Boot;
struct { Picker *PickerContext; bool HideAuxiliary, Refresh; OC_BOOT_ENTRY *BootEntry; } mGuiContext;
struct { unsigned TimeOutSeconds; } mDrawContext;
unsigned Stored, Writes, BootNextStatus;
static unsigned Get(const wchar_t *key, EFI_GUID *g, void *attr, UINTN *size, void *out) {
  if (!wcscmp(key,L"OCBtNext")) { assert(*size==2 && *g==100);return BootNextStatus; }
  if (!wcscmp(key,L"BootNext")) { assert(*size==2 && *g==200);return BootNextStatus; }
  assert(!wcscmp(key,L"B760LastOS") && *g==100 && *size==1);
  if (Stored==0) return EFI_NOT_FOUND;
  *(UINT8*)out = Stored; return 0;
}
static unsigned Put(const wchar_t *key, EFI_GUID *g, unsigned attr, UINTN size, UINT8 *value) {
  assert(!wcscmp(key,L"B760LastOS") && *g==100 && attr==7 && size==1);
  Stored=*value; ++Writes; return 0;
}
struct { __typeof__(&Get) GetVariable; __typeof__(&Put) SetVariable; } runtime={Get,Put}, *gRT=&runtime;
"""
test = r"""
static void start(Picker *Context) {
  EFI_GUID GlobalGuid=200;
  UINT16 BootNext;
  UINTN Size;
  EFI_STATUS Status;
  BOOTNEXT_BODY
}
static void menu(Boot *BootContext, OC_BOOT_ENTRY **BootEntries) {
  EFI_STATUS Status;
  UINTN Index,Size;
  UINT8 Last, Choice;
  BOOLEAN Remember;
  START_BODY
  WRITE_BODY
}
int main(void) {
  OC_BOOT_ENTRY mac={.Type=2,.Name=L"macOS"}, linux_os={.Type=128,.Name=L"Linux",.PathName=L"Linux.efi",.IsCustom=true};
  OC_BOOT_ENTRY recovery={.Type=4,.Name=L"Recovery"}, update={.Type=2,.IsAppleInstaller=true}, tool={.Type=128,.Name=L"Memtest",.PathName=L"Memtest.efi",.IsCustom=true};
  OC_BOOT_ENTRY *all[]={&linux_os,&mac,&update};
  Boot ctx={&linux_os,2};
  Picker picker={true,true};
  mGuiContext.PickerContext=&picker;
  mGuiContext.HideAuxiliary=true;
  mGuiContext.BootEntry=&mac;
  BootNextStatus=EFI_NOT_FOUND;
  start(&picker);
  mDrawContext.TimeOutSeconds=30;
  menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Writes==0);
  mDrawContext.TimeOutSeconds=0;
  mGuiContext.BootEntry=&linux_os;
  menu(&ctx,all); assert(Stored==2 && Writes==1);
  ctx.DefaultEntry=&mac;
  menu(&ctx,all); assert(ctx.DefaultEntry==&linux_os && Writes==1);
  mGuiContext.BootEntry=&mac;
  mDrawContext.TimeOutSeconds=30;
  menu(&ctx,all); assert(Stored==2 && Writes==1);
  mDrawContext.TimeOutSeconds=0;
  for (int n=0;n<2;++n) {
    picker.CustomBootGuid=n;
    for (int rc=0;rc<=1;++rc) {
      BootNextStatus=rc; start(&picker);
      ctx.DefaultEntry=&mac;
      menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Stored==2 && Writes==1);
    }
  }
  BootNextStatus=EFI_NOT_FOUND;
  start(&picker);
  ctx.DefaultEntry=&update; ctx.BootEntryCount=3;
  menu(&ctx,all); assert(ctx.DefaultEntry==&update && Stored==2 && Writes==1);
  ctx.DefaultEntry=&mac;
  menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Stored==2 && Writes==1);
  ctx.BootEntryCount=2;
  mGuiContext.HideAuxiliary=false;
  menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Stored==2 && Writes==1);
  mGuiContext.HideAuxiliary=true;
  picker.AllowSetDefault=false;
  menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Stored==2 && Writes==1);
  picker.AllowSetDefault=true;
  mGuiContext.Refresh=true; menu(&ctx,all); assert(Stored==2 && Writes==1);
  mGuiContext.Refresh=false;
  mGuiContext.BootEntry=&recovery; menu(&ctx,all); assert(Stored==2 && Writes==1);
  mGuiContext.BootEntry=&tool; menu(&ctx,all); assert(Stored==2 && Writes==1);
  mGuiContext.BootEntry=&mac; menu(&ctx,all); assert(Stored==1 && Writes==2);
  ctx.DefaultEntry=&linux_os; mDrawContext.TimeOutSeconds=30;
  menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Writes==2);
  Stored=255;ctx.DefaultEntry=&linux_os;
  menu(&ctx,all); assert(ctx.DefaultEntry==&mac && Writes==2);
  Stored=2;ctx.DefaultEntry=&mac;
  all[0]=&tool;menu(&ctx,all);assert(ctx.DefaultEntry==&mac && Writes==2);
  mac.IsExternal=true;assert(NormalOs(&mac)==0);
  linux_os.PathName=L"Other.efi";assert(NormalOs(&linux_os)==0);
  puts("PASS: cold start, both choices, timeout, repeat, BootNext, read error, installer, auxiliary, policy lock, refresh, recovery, tools, invalid record, missing Linux, external media, exact tool path.");
}
"""
test = test.replace("BOOTNEXT_BODY",boot_next).replace("START_BODY",init).replace("WRITE_BODY",write)
with TemporaryDirectory(dir=Path.cwd()) as tmp:
    exe = Path(tmp) / "policy-test"
    subprocess.run(
        ["gcc", "-std=gnu11", "-Wall", "-Werror", "-xc", "-", "-o", exe],
        input=shim + declarations + test, text=True, check=True,
    )
    subprocess.run([exe], check=True)
