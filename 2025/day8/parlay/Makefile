VARIANT ?=
BUILD_DIR := build$(if $(VARIANT),-$(VARIANT),)
DATA_LINK := data.in
INPUT ?= sample

.PHONY: set_input run bench perf strace build

bench: $(BUILD_DIR)/main $(DATA_LINK)
	hyperfine './$(BUILD_DIR)/main < $(DATA_LINK)'

$(BUILD_DIR)/Makefile: CMakeLists.txt
	cmake -B $(BUILD_DIR) -S . -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_BUILD_TYPE=Release -DVARIANT=$(VARIANT)

$(BUILD_DIR)/main: $(BUILD_DIR)/Makefile main.cpp
	cmake --build $(BUILD_DIR)

$(DATA_LINK):
	@echo "error: $(DATA_LINK) not found -- run 'make set_input INPUT=sample' or 'make set_input INPUT=input' first" >&2
	@exit 1

build: $(BUILD_DIR)/main

run: $(BUILD_DIR)/main $(DATA_LINK)
	./$(BUILD_DIR)/main < $(DATA_LINK)

perf: $(BUILD_DIR)/main $(DATA_LINK)
	perf record -g --call-graph dwarf -o perf.data -- ./$(BUILD_DIR)/main < $(DATA_LINK)
	perf report -i perf.data

strace: $(BUILD_DIR)/main $(DATA_LINK)
	strace -c ./$(BUILD_DIR)/main < $(DATA_LINK)

set_input:
	ln -sf ../$(INPUT).in $(DATA_LINK)
