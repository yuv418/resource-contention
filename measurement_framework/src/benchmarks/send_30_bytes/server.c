#include <stdint.h>
#include <string.h>
#include <sys/socket.h>
#include <stdio.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

#include "shared.h"

int main() {
	int sock;
	struct sockaddr_in saddr;
	struct sockaddr_in caddr;
	socklen_t csocklen;
	ssize_t recved;
	uint8_t buf[BYTES_TO_RECV];
	int i;

	sock = socket(AF_INET, SOCK_DGRAM, 0);
	if (sock < 0) { perror("sock < 0"); return 1; }

	saddr.sin_family = AF_INET;
	saddr.sin_port = htons(PORT);
	saddr.sin_addr.s_addr = INADDR_ANY;

	if (bind(sock, (struct sockaddr*) &saddr, sizeof(saddr))) { perror("bind "); return 1; }
	
	printf("Listening on port %d\n", PORT);

	for (i = 0; i < ITERS; i++) {
		recved = recvfrom(sock, &buf, BYTES_TO_RECV, 0, (struct sockaddr*) &caddr, &csocklen);
		printf("iter %d received %zu bytes\n", i, recved);
	}

	close(sock);

	return 0;

}
