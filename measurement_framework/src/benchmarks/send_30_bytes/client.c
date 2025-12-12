// https://stackoverflow.com/questions/47471445/how-to-simply-send-udp-data-in-c
// https://matrixsust.blogspot.com/2011/10/udp-server-client-in-c.html
#include <arpa/inet.h>
#include <errno.h>
#include <netdb.h>
#include <netinet/in.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

#include "shared.h"

int main() {
    int sock;
    struct sockaddr_in saddr;
    struct hostent *host;
    ssize_t sent;
    uint8_t buf[BYTES_TO_RECV];
    int i;
    struct timespec ts;
    int res;

    // From
    // https://stackoverflow.com/questions/1157209/is-there-an-alternative-sleep-function-in-c-to-milliseconds

    for (i = 0; i < BYTES_TO_RECV; ++i) {
        buf[i] = 30;
    }

    host = gethostbyname((char *)"127.0.0.1");
    sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        perror("sock < 0");
        return 1;
    }

    saddr.sin_family = AF_INET;
    saddr.sin_port = htons(PORT);
    saddr.sin_addr = *((struct in_addr *)host->h_addr);
    // Idk why
    bzero(&(saddr.sin_zero), 8);

    ts.tv_sec = 0;
    ts.tv_nsec = 250000000;

    for (int i = 0; i < ITERS; i++) {
        sent = sendto(sock, buf, BYTES_TO_RECV, 0, (struct sockaddr *)&saddr,
                      sizeof(struct sockaddr));
        printf("iter %d sent %zu bytes\n", i, sent);

        do {
            res = nanosleep(&ts, &ts);
        } while (res && errno == EINTR);
    }

    close(sock);

    return 0;
}
