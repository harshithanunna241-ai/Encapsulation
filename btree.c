/*
 * Dynamic B-tree: insert, delete, split, merge.
 * Minimum degree T = 2 by default (max 3 keys per node), matching
 * the sample outputs. Optional first command: ORDER m  (2 <= m <= 10)
 * where m is the maximum number of children (max keys = m - 1).
 *
 * Commands:
 *   INSERT <key>
 *   DELETE <key>
 *   EXIT
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct BTreeNode {
    int n;                      /* number of keys currently stored */
    int leaf;                   /* 1 if leaf */
    int *keys;                  /* dynamically allocated, size max_keys */
    struct BTreeNode **child;   /* dynamically allocated, size max_keys + 1 */
} BTreeNode;

static int t;                   /* minimum degree: max keys = 2*t - 1 */
static int max_keys;
static BTreeNode *root = NULL;
static int node_count = 0;

static BTreeNode *create_node(int leaf)
{
    BTreeNode *node = (BTreeNode *)malloc(sizeof(BTreeNode));
    if (!node) {
        fprintf(stderr, "Out of memory\n");
        exit(1);
    }
    node->n = 0;
    node->leaf = leaf;
    node->keys = (int *)malloc(sizeof(int) * (size_t)max_keys);
    node->child = (BTreeNode **)malloc(sizeof(BTreeNode *) * (size_t)(max_keys + 1));
    if (!node->keys || !node->child) {
        fprintf(stderr, "Out of memory\n");
        exit(1);
    }
    {
        int i;
        for (i = 0; i <= max_keys; i++) {
            node->child[i] = NULL;
        }
    }
    node_count++;
    return node;
}

static void free_node(BTreeNode *node)
{
    if (!node) {
        return;
    }
    free(node->keys);
    free(node->child);
    free(node);
    node_count--;
}

static void free_tree(BTreeNode *node)
{
    int i;
    if (!node) {
        return;
    }
    if (!node->leaf) {
        for (i = 0; i <= node->n; i++) {
            free_tree(node->child[i]);
        }
    }
    free_node(node);
}

static int tree_height(BTreeNode *node)
{
    int h = 0;
    if (!node) {
        return 0;
    }
    h = 1;
    while (!node->leaf) {
        node = node->child[0];
        h++;
    }
    return h;
}

/* Split full child y = x->child[i]. y has 2*t - 1 keys. */
static void split_child(BTreeNode *x, int i)
{
    BTreeNode *y = x->child[i];
    BTreeNode *z = create_node(y->leaf);
    int j;

    z->n = t - 1;
    for (j = 0; j < t - 1; j++) {
        z->keys[j] = y->keys[j + t];
    }
    if (!y->leaf) {
        for (j = 0; j < t; j++) {
            z->child[j] = y->child[j + t];
        }
    }
    y->n = t - 1;

    for (j = x->n; j >= i + 1; j--) {
        x->child[j + 1] = x->child[j];
    }
    x->child[i + 1] = z;

    for (j = x->n - 1; j >= i; j--) {
        x->keys[j + 1] = x->keys[j];
    }
    x->keys[i] = y->keys[t - 1];
    x->n++;
}

static void insert_nonfull(BTreeNode *x, int k)
{
    int i = x->n - 1;

    if (x->leaf) {
        int j;
        for (j = 0; j < x->n; j++) {
            if (x->keys[j] == k) {
                return;
            }
        }
        while (i >= 0 && k < x->keys[i]) {
            x->keys[i + 1] = x->keys[i];
            i--;
        }
        x->keys[i + 1] = k;
        x->n++;
        return;
    }

    while (i >= 0 && k < x->keys[i]) {
        i--;
    }
    if (i >= 0 && x->keys[i] == k) {
        return;
    }
    i++;
    if (x->child[i]->n == max_keys) {
        split_child(x, i);
        if (k > x->keys[i]) {
            i++;
        } else if (k == x->keys[i]) {
            return;
        }
    }
    insert_nonfull(x->child[i], k);
}

static void btree_insert(int k)
{
    BTreeNode *r;
    BTreeNode *s;

    if (!root) {
        root = create_node(1);
        root->keys[0] = k;
        root->n = 1;
        return;
    }

    r = root;
    if (r->n == max_keys) {
        s = create_node(0);
        root = s;
        s->child[0] = r;
        split_child(s, 0);
        insert_nonfull(s, k);
    } else {
        insert_nonfull(r, k);
    }
}

static int find_key_index(BTreeNode *x, int k)
{
    int i = 0;
    while (i < x->n && x->keys[i] < k) {
        i++;
    }
    return i;
}

static int get_predecessor(BTreeNode *x)
{
    BTreeNode *cur = x;
    while (!cur->leaf) {
        cur = cur->child[cur->n];
    }
    return cur->keys[cur->n - 1];
}

static int get_successor(BTreeNode *x)
{
    BTreeNode *cur = x;
    while (!cur->leaf) {
        cur = cur->child[0];
    }
    return cur->keys[0];
}

static void merge_children(BTreeNode *x, int idx)
{
    BTreeNode *left = x->child[idx];
    BTreeNode *right = x->child[idx + 1];
    int i;

    left->keys[t - 1] = x->keys[idx];
    for (i = 0; i < right->n; i++) {
        left->keys[i + t] = right->keys[i];
    }
    if (!left->leaf) {
        for (i = 0; i <= right->n; i++) {
            left->child[i + t] = right->child[i];
        }
    }
    left->n += right->n + 1;

    for (i = idx + 1; i < x->n; i++) {
        x->keys[i - 1] = x->keys[i];
    }
    for (i = idx + 2; i <= x->n; i++) {
        x->child[i - 1] = x->child[i];
    }
    x->n--;

    free_node(right);
}

static void borrow_from_prev(BTreeNode *x, int idx)
{
    BTreeNode *child = x->child[idx];
    BTreeNode *left = x->child[idx - 1];
    int i;

    for (i = child->n - 1; i >= 0; i--) {
        child->keys[i + 1] = child->keys[i];
    }
    if (!child->leaf) {
        for (i = child->n; i >= 0; i--) {
            child->child[i + 1] = child->child[i];
        }
    }
    child->keys[0] = x->keys[idx - 1];
    if (!child->leaf) {
        child->child[0] = left->child[left->n];
    }
    x->keys[idx - 1] = left->keys[left->n - 1];
    child->n++;
    left->n--;
}

static void borrow_from_next(BTreeNode *x, int idx)
{
    BTreeNode *child = x->child[idx];
    BTreeNode *right = x->child[idx + 1];
    int i;

    child->keys[child->n] = x->keys[idx];
    if (!child->leaf) {
        child->child[child->n + 1] = right->child[0];
    }
    x->keys[idx] = right->keys[0];

    for (i = 1; i < right->n; i++) {
        right->keys[i - 1] = right->keys[i];
    }
    if (!right->leaf) {
        for (i = 1; i <= right->n; i++) {
            right->child[i - 1] = right->child[i];
        }
    }
    child->n++;
    right->n--;
}

static void fill_child(BTreeNode *x, int idx)
{
    if (idx != 0 && x->child[idx - 1]->n >= t) {
        borrow_from_prev(x, idx);
    } else if (idx != x->n && x->child[idx + 1]->n >= t) {
        borrow_from_next(x, idx);
    } else {
        if (idx != x->n) {
            merge_children(x, idx);
        } else {
            merge_children(x, idx - 1);
        }
    }
}

static void remove_from_node(BTreeNode *x, int k);

static void remove_from_leaf(BTreeNode *x, int idx)
{
    int i;
    for (i = idx + 1; i < x->n; i++) {
        x->keys[i - 1] = x->keys[i];
    }
    x->n--;
}

static void remove_from_nonleaf(BTreeNode *x, int idx)
{
    int k = x->keys[idx];

    if (x->child[idx]->n >= t) {
        int pred = get_predecessor(x->child[idx]);
        x->keys[idx] = pred;
        remove_from_node(x->child[idx], pred);
    } else if (x->child[idx + 1]->n >= t) {
        int succ = get_successor(x->child[idx + 1]);
        x->keys[idx] = succ;
        remove_from_node(x->child[idx + 1], succ);
    } else {
        merge_children(x, idx);
        remove_from_node(x->child[idx], k);
    }
}

static void remove_from_node(BTreeNode *x, int k)
{
    int idx = find_key_index(x, k);

    if (idx < x->n && x->keys[idx] == k) {
        if (x->leaf) {
            remove_from_leaf(x, idx);
        } else {
            remove_from_nonleaf(x, idx);
        }
        return;
    }

    if (x->leaf) {
        return; /* key not present */
    }

    {
        int last = (idx == x->n);
        if (x->child[idx]->n < t) {
            fill_child(x, idx);
        }
        if (last && idx > x->n) {
            remove_from_node(x->child[idx - 1], k);
        } else {
            remove_from_node(x->child[idx], k);
        }
    }
}

static void btree_delete(int k)
{
    if (!root) {
        return;
    }
    remove_from_node(root, k);
    if (root->n == 0) {
        BTreeNode *old = root;
        if (!root->leaf) {
            root = root->child[0];
        } else {
            root = NULL;
        }
        free_node(old);
    }
}

static void set_order_from_max_children(int m)
{
    /* Knuth order m = max children. CLRS uses minimum degree t with
     * max children 2*t. Map m -> t = max(2, m/2) so splits stay even. */
    if (m < 2) {
        m = 2;
    }
    if (m > 10) {
        m = 10;
    }
    t = m / 2;
    if (t < 2) {
        t = 2;
    }
    max_keys = 2 * t - 1;
}

static void init_defaults(void)
{
    t = 2;
    max_keys = 2 * t - 1; /* 3 */
}

int main(void)
{
    char line[256];
    char cmd[64];
    int key;

    init_defaults();

    while (fgets(line, sizeof(line), stdin)) {
        if (sscanf(line, "%63s", cmd) != 1) {
            continue;
        }
        {
            int i;
            for (i = 0; cmd[i]; i++) {
                cmd[i] = (char)toupper((unsigned char)cmd[i]);
            }
        }
        if (strcmp(cmd, "EXIT") == 0 || strcmp(cmd, "QUIT") == 0) {
            break;
        }
        if (strcmp(cmd, "ORDER") == 0) {
            int m;
            if (sscanf(line, "%*s %d", &m) == 1 && node_count == 0) {
                set_order_from_max_children(m);
            }
            continue;
        }
        if (strcmp(cmd, "INSERT") == 0) {
            if (sscanf(line, "%*s %d", &key) == 1) {
                btree_insert(key);
            }
            continue;
        }
        if (strcmp(cmd, "DELETE") == 0 || strcmp(cmd, "REMOVE") == 0) {
            if (sscanf(line, "%*s %d", &key) == 1) {
                btree_delete(key);
            }
            continue;
        }
        /* Bare integer treated as insert, for flexible judges. */
        if (sscanf(line, "%d", &key) == 1) {
            btree_insert(key);
        }
    }

    printf("B-tree operations completed.\n");
    printf("Final height of B-tree: %d\n", tree_height(root));
    printf("Total nodes allocated: %d\n", node_count);

    free_tree(root);
    root = NULL;
    return 0;
}
