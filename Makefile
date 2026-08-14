CC = gcc
CFLAGS = -Wall -Wextra -O2 -std=c11

all: btree Program

btree: btree.c
	$(CC) $(CFLAGS) -o btree btree.c

Program: Program.c
	$(CC) $(CFLAGS) -o Program Program.c

clean:
	rm -f btree Program

.PHONY: all clean
