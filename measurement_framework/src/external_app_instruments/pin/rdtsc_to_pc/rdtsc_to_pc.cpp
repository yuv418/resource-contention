// Adapted from inscount0.cpp from PIN example source code

/*
 * Copyright (C) 2004-2021 Intel Corporation.
 * SPDX-License-Identifier: MIT
 */

#include "pin.H"
#include <fstream>
#include <iostream>
#include <sys/types.h>
#include <unistd.h>
using std::cerr;
using std::cout;
using std::endl;
using std::ios;
using std::ofstream;
using std::string;

// inspired by proccount, inscount0, and the malloc instrumentation one
#define OUTINSTR 1

ofstream OutFile;
PIN_MUTEX mtx;
// pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;

// The running count of instructions is kept here
// make it static to help the compiler optimize docount
static UINT64 icount = 0;
static UINT32 cycles_high, cycles_low;

static __inline__ void rdtsc(void) {
    __asm__ __volatile__("CPUID\n\t"
                         "RDTSC\n\t"
                         "mov %%edx, %0\n\t"
                         "mov %%eax, %1\n\t"
                         : "=r"(cycles_high), "=r"(cycles_low)::"%rax", "rbx",
                           "rcx", "rdx");
}

// This function is called before every instruction is executed
VOID docount(ADDRINT pc) {
    uint64_t tsc;

    if (icount == 0) {
        rdtsc();
        tsc = ((uint64_t)cycles_high << 32) | cycles_low;

        PIN_MutexLock(&mtx);
        {
            // cout << "hi" << endl;
            OutFile << std::hex << pc << " tsc " << std::dec << tsc << " "
                    << gettid() << endl;
            OutFile.flush();
        }
        PIN_MutexUnlock(&mtx);
    }
    icount = (icount + 1) % OUTINSTR;
}

// Pin calls this function every time a new instruction is encountered
// inspired by malloctrace.cpp
VOID Image(IMG img, VOID *v) {
    // Insert a call to docount before every instruction, no arguments are
    // passed
    RTN mainFn = RTN_FindByName(img, "main");
    if (RTN_Valid(mainFn)) {
        RTN_Open(mainFn);
        for (INS i = RTN_InsHead(mainFn); INS_Valid(i); i = INS_Next(i)) {
            INS_InsertCall(i, IPOINT_BEFORE, (AFUNPTR)docount, IARG_INST_PTR,
                           IARG_END);
        }
        RTN_Close(mainFn);
    }
}

KNOB<string> KnobOutputFile(KNOB_MODE_WRITEONCE, "pintool", "o", "inscount.out",
                            "specify output file name");

// This function is called when the application exits
VOID Fini(INT32 code, VOID *v) {
    // Write to a file since cout and cerr maybe closed by the application
    OutFile.setf(ios::showbase);
    OutFile << "Count " << icount << endl;
    OutFile.close();
}

/* ===================================================================== */
/* Print Help Message                                                    */
/* ===================================================================== */

INT32 Usage() {
    cerr << "This tool counts the number of dynamic instructions executed"
         << endl;
    cerr << endl << KNOB_BASE::StringKnobSummary() << endl;
    return -1;
}

/* ===================================================================== */
/* Main                                                                  */
/* ===================================================================== */
/*   argc, argv are the entire command line: pin -t <toolname> -- ...    */
/* ===================================================================== */

// https://gist.github.com/beejeebus/cc4fb07472cf5a0afd41

int main(int argc, char *argv[]) {

    // Initialize pin
    PIN_InitSymbols();
    if (PIN_Init(argc, argv))
        return Usage();

    OutFile.open(KnobOutputFile.Value().c_str());

    // Register Instruction to be called to instrument instructions
    IMG_AddInstrumentFunction(Image, 0);

    // Register Fini to be called when the application exits
    PIN_AddFiniFunction(Fini, 0);

    // Start the program, never returns
    PIN_StartProgram();

    return 0;
}
