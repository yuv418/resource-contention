CFLAGS := -Wall -Werror -Wno-unknown-pragmas -DPIN_CRT=1 -fno-stack-protector -fno-exceptions -funwind-tables -fasynchronous-unwind-tables -fno-rtti -DTARGET_IA32E -DHOST_IA32E -fPIC -DTARGET_LINUX -fabi-version=2 -faligned-new -O3 -fomit-frame-pointer -fno-strict-aliasing  -Wno-dangling-pointer
INCLUDES :=  -I/opt/pin/source/include/pin -I/opt/pin/source/include/pin/gen -isystem /opt/pin/extras/cxx/include -isystem /opt/pin/extras/crt/include -isystem /opt/pin/extras/crt/include/arch-x86_64 -isystem /opt/pin/extras/crt/include/kernel/uapi -isystem /opt/pin/extras/crt/include/kernel/uapi/asm-x86 -I/opt/pin/extras/components/include -I/opt/pin/extras/xed-intel64/include/xed -I/opt/pin/source/tools/Utils -I/opt/pin/source/tools/InstLib

LDFLAGS := -shared -Wl,--hash-style=sysv /opt/pin/intel64/runtime/pincrt/crtbeginS.o -Wl,-Bsymbolic -Wl,--version-script=/opt/pin/source/include/pin/pintool.ver -fabi-version=2
LDLIBS := -L/opt/pin/intel64/runtime/pincrt -L/opt/pin/intel64/lib -L/opt/pin/intel64/lib-ext -L/opt/pin/extras/xed-intel64/lib -lpin -lxed /opt/pin/intel64/runtime/pincrt/crtendS.o -lpindwarf -ldwarf -ldl-dynamic -nostdlib -lc++ -lc++abi -lm-dynamic -lc-dynamic -lunwind-dynamic

all:
	g++ $(CFLAGS) $(INCLUDES) -c -o $(PIN_OUTPUT_NAME).o $(PIN_INSTRUMENT_SRCFILE)
	g++ $(LDFLAGS) -o $(PIN_OUTPUT_NAME).so $(PIN_OUTPUT_NAME).o $(LDLIBS)
	rm $(PIN_OUTPUT_NAME).o
