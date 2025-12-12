CFLAGS=-Wall

all: client server

client:
	gcc $(CFLAGS) client.c -o $(OUTDIR)/client

server:
	gcc $(CFLAGS) server.c -o $(OUTDIR)/server

clean:
	rm $(OUTDIR)/client $(OUTDIR)/server
