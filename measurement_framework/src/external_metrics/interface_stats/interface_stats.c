/*
 * Get interface stats.
 *
 * EH plugins/network.rb retrieves the following for each interface:
 *  :name, :bytes_in, :bytes_out, :packets_in, :packets_out
 */

// https://gist.github.com/beejeebus/cc4fb07472cf5a0afd41

#include <inttypes.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

#include <netlink/cache.h>
#include <netlink/netlink.h>
#include <netlink/route/link.h>

static uint32_t cycles_low, cycles_low1, cycles_high, cycles_high1;
static uint64_t tsc, tsc1;

static __inline__ unsigned long long rdtsc(void) {
  __asm__ __volatile__("CPUID\n\t"
                       "RDTSC\n\t"
                       "mov %%edx, %0\n\t"
                       "mov %%eax, %1\n\t"
                       : "=r"(cycles_high), "=r"(cycles_low)::"%rax", "rbx",
                         "rcx", "rdx");
}

static __inline__ unsigned long long rdtsc1(void) {
  __asm__ __volatile__("CPUID\n\t"
                       "RDTSC\n\t"
                       "mov %%edx, %0\n\t"
                       "mov %%eax, %1\n\t"
                       : "=r"(cycles_high1), "=r"(cycles_low1)::"%rax", "rbx",
                         "rcx", "rdx");
}

int main(void) {
  struct rtnl_link *link;
  struct nl_sock *socket;
  uint64_t bytes_in, bytes_out, bytes_out_last, packets_in, packets_out;
  uint64_t delta_bytes, tsc_last;
  uint64_t tsc;
  struct timespec deadline;

  deadline.tv_sec = 0;
  deadline.tv_nsec = 1000000;
  bytes_out_last = 0;
  tsc_last = 0;
  tsc = 0;

  socket = nl_socket_alloc();
  nl_connect(socket, NETLINK_ROUTE);

  while (rtnl_link_get_kernel(socket, 0, "lo", &link) >= 0) {

    bytes_out = rtnl_link_get_stat(link, RTNL_LINK_TX_BYTES);
    rdtsc();

    tsc = (((uint64_t)cycles_high) << 32) | cycles_low;
    if (bytes_out != bytes_out_last) {

      // kb per ns
      delta_bytes = (uint64_t)(((double)(bytes_out - bytes_out_last)) /
                               ((double)(tsc - tsc_last)) * 1000000000);
      printf("delta_bytes %" PRIu64 " bytes_out %" PRIu64 " rdtsc %" PRIu64
             " bytes_out_last %" PRIu64 " rdtsc_last %" PRIu64 "\n",
             delta_bytes, bytes_out, tsc, bytes_out_last, tsc_last);
      fflush(stdout);
      tsc_last = tsc;
      bytes_out_last = bytes_out;
    }

    rtnl_link_put(link);

    // nanosleep(&deadline, &deadline);
  }

  nl_socket_free(socket);
}
