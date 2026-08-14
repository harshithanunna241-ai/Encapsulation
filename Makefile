CC = gcc
CFLAGS = -Wall -Wextra -O2 -std=c11

all: btree

btree: btree.c
	$(CC) $(CFLAGS) -o btree btree.c

clean:
	rm -f btree

.PHONY: all clean
