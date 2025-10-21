#include "memory_utils.h"
#include <stdio.h>
#include <stdlib.h>

#include <string.h>
#include <stdint.h>
#include <sys/mman.h>
#include <errno.h>
#include <bits/mman-linux.h>


#ifndef MAP_ANONYMOUS
#define MAP_ANONYMOUS MAP_ANON
#endif

#define HUGE_PAGE_SIZE (2 * 1024 * 1024)
#define MAX_LINES 1024
#define LINE_LEN 64

int main(int argc, char* argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <5-digit SRNO>\n", argv[0]);
        return 1;
    }
    int srno = atoi(argv[1]);

    memory_init(srno);
    
    FILE *fp = fopen("addresses.txt", "r");
    if (!fp) {
        perror("Failed to open hugepages.txt");
        return 1;
    }

    char *addr_lines[MAX_LINES];
    int line_count = 0;

    while (line_count < MAX_LINES) {
        char buffer[LINE_LEN];
        if (!fgets(buffer, sizeof(buffer), fp)) break;

        // Remove newline
        buffer[strcspn(buffer, "\n")] = 0;

        addr_lines[line_count] = strdup(buffer);
        if (!addr_lines[line_count]) {
            perror("strdup failed");
            return 1;
        }

        line_count++;
    }
    fclose(fp);

    printf("Read %d addresses from hugepages.txt\n", line_count);

    for (int i = 0; i < line_count; i++) {
        if (i==96) {
            printf("addr_lines[%d]: %s\n", i, addr_lines[i]);
            break;
        }
        uintptr_t addr_int = strtoull(addr_lines[i], NULL, 10);
        void *addr = (void*)addr_int;

        void *p = mmap(NULL, HUGE_PAGE_SIZE, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_HUGETLB, -1, 0);

        if (p == MAP_FAILED) {
            fprintf(stderr, "mmap failed: %s\n", strerror(errno));
        } else {
            printf("Allocated 2MB hugepage at %p\n", p);
        }


        // free(addr_lines[i]);
    }
    // Make changes here to allocate huge pages to specific addresses
    // You can call allocate_huge_page with the desired addresses or write your own logic
    // Example usage for allocating huge page at address addr
    // allocate_huge_page(addr);
    printf("Custom huge page allocation logic goes here.\n");
    // Do not make changes below
    // Benchmark memory
    memory_benchmark();

    return 0;
}
