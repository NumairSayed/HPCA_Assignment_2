SHELL := /bin/bash
.SILENT:

.PHONY: all build run exec clean

all: build run

build:
	gcc main.c memory_utils.o -o main

run: exec

exec:
	if [ -z "$(SRNO)" ]; then echo "SRNO is required. Usage: make all SRNO=12345"; exit 1; fi; \
		./main $(SRNO)
# record:
# 	if [ -z "$(SRNO)" ]; then echo "SRNO is required. Usage: make record SRNO=12345"; exit 1; fi; \
# 	sudo perf stat -e dTLB-loads,dTLB-load-misses,iTLB-loads,iTLB-load-misses ./main $(SRNO)

record:
	if [ -z "$(SRNO)" ]; then \
		echo "SRNO is required. Usage: make record SRNO=12345"; \
		exit 1; \
	fi; \
	sudo perf mem record ./main $(SRNO)


clean:
	rm -f main