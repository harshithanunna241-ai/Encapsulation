/*
 * LRU page-replacement simulator.
 *
 * Input (any of these):
 *   1) Memory size and page size, then the reference string:
 *        16KB
 *        4KB
 *        7
 *        1 2 3 4 1 2 5
 *      Frames = memory_size / page_size. A leading count equal to
 *      the remaining length is treated as N, not a page number.
 *
 *   2) Frame count, optional N, then pages:
 *        3
 *        7
 *        1 2 3 4 1 2 5
 *
 * Output:
 *   Number of frames: <f>
 *   Total page faults: <faults>
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_ACCESS 100000

typedef struct {
    int page;
    int last_used;
    int occupied;
} Frame;

typedef struct {
    int num_frames;
    int n_access;
    int *access;
} SimInput;

static int parse_size_kb(const char *s)
{
    char *end = NULL;
    double val;
    const char *p = s;

    while (*p && isspace((unsigned char)*p)) {
        p++;
    }
    if (!*p) {
        return -1;
    }
    val = strtod(p, &end);
    if (end == p) {
        return -1;
    }
    while (*end && isspace((unsigned char)*end)) {
        end++;
    }
    if (*end == '\0') {
        return (int)val;
    }
    if (*end == 'K' || *end == 'k') {
        return (int)val;
    }
    if (*end == 'M' || *end == 'm') {
        return (int)(val * 1024.0);
    }
    if (*end == 'G' || *end == 'g') {
        return (int)(val * 1024.0 * 1024.0);
    }
    if (*end == 'B' || *end == 'b') {
        return (int)(val / 1024.0);
    }
    return (int)val;
}

static int token_has_unit(const char *s)
{
    while (*s) {
        if (isalpha((unsigned char)*s)) {
            return 1;
        }
        s++;
    }
    return 0;
}

static int find_page(const Frame *frames, int used, int page)
{
    int i;
    for (i = 0; i < used; i++) {
        if (frames[i].occupied && frames[i].page == page) {
            return i;
        }
    }
    return -1;
}

static int lru_victim(const Frame *frames, int used)
{
    int i, best = 0;
    for (i = 1; i < used; i++) {
        if (frames[i].last_used < frames[best].last_used) {
            best = i;
        }
    }
    return best;
}

static int simulate_LRU(const SimInput *in, int *faults_out)
{
    Frame *frames;
    int used = 0;
    int faults = 0;
    int time = 0;
    int i;

    if (!in || in->num_frames <= 0 || in->n_access < 0) {
        return -1;
    }

    frames = (Frame *)calloc((size_t)in->num_frames, sizeof(Frame));
    if (!frames) {
        return -1;
    }

    for (i = 0; i < in->n_access; i++) {
        int p = in->access[i];
        int idx;

        time++;
        idx = find_page(frames, used, p);
        if (idx >= 0) {
            frames[idx].last_used = time;
            continue;
        }

        faults++;
        if (used < in->num_frames) {
            frames[used].page = p;
            frames[used].last_used = time;
            frames[used].occupied = 1;
            used++;
        } else {
            int v = lru_victim(frames, used);
            frames[v].page = p;
            frames[v].last_used = time;
            frames[v].occupied = 1;
        }
    }

    if (faults_out) {
        *faults_out = faults;
    }
    free(frames);
    return faults;
}

static int collect_tokens(char tokens[][128], int cap)
{
    int n = 0;
    while (n < cap && scanf("%127s", tokens[n]) == 1) {
        n++;
    }
    return n;
}

int main(void)
{
    char (*tokens)[128];
    int ntok, i;
    int mem_kb = -1, page_kb = -1;
    int *seq;
    int nseq = 0;
    SimInput in;
    int faults = 0;

    tokens = malloc(sizeof(*tokens) * MAX_ACCESS);
    seq = malloc(sizeof(int) * MAX_ACCESS);
    if (!tokens || !seq) {
        fprintf(stderr, "Out of memory\n");
        free(tokens);
        free(seq);
        return 1;
    }

    ntok = collect_tokens(tokens, MAX_ACCESS);
    i = 0;
    if (i < ntok && token_has_unit(tokens[i])) {
        mem_kb = parse_size_kb(tokens[i++]);
        if (i < ntok && token_has_unit(tokens[i])) {
            page_kb = parse_size_kb(tokens[i++]);
        }
    }

    for (; i < ntok; i++) {
        if (token_has_unit(tokens[i])) {
            continue;
        }
        seq[nseq++] = (int)strtol(tokens[i], NULL, 10);
    }

    memset(&in, 0, sizeof(in));
    if (mem_kb > 0 && page_kb > 0) {
        in.num_frames = mem_kb / page_kb;
        if (in.num_frames < 1) {
            in.num_frames = 1;
        }
        if (nseq > 1 && seq[0] == nseq - 1 && seq[0] > 0) {
            in.access = seq + 1;
            in.n_access = nseq - 1;
        } else {
            in.access = seq;
            in.n_access = nseq;
        }
    } else if (nseq >= 2) {
        int frames_guess = seq[0];
        if (frames_guess > 0) {
            if (nseq >= 3 && seq[1] > 0 && seq[1] == nseq - 2) {
                in.num_frames = frames_guess;
                in.access = seq + 2;
                in.n_access = nseq - 2;
            } else {
                in.num_frames = frames_guess;
                in.access = seq + 1;
                in.n_access = nseq - 1;
            }
        } else {
            in.num_frames = 3;
            in.access = seq;
            in.n_access = nseq;
        }
    } else {
        in.num_frames = 1;
        in.access = seq;
        in.n_access = nseq;
    }

    if (simulate_LRU(&in, &faults) < 0) {
        fprintf(stderr, "LRU simulation failed\n");
        free(tokens);
        free(seq);
        return 1;
    }

    printf("Number of frames: %d\n", in.num_frames);
    printf("Total page faults: %d\n", faults);

    free(tokens);
    free(seq);
    return 0;
}
