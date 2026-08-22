REPS ?= 20
SOLVER ?= kruskal_seq
SOLVERS := kruskal_seq kruskal_seq_parlay kruskal_par boruvka_implicit boruvka_explicit

BUILD_DIR := build
DEBUG_DIR := build-debug
DATA_LINK := data.in
INPUT ?= sample

.PHONY: set_input run bench perf strace build debug clean

bench: build $(DATA_LINK)
	hyperfine $(foreach s,$(SOLVERS),'./$(BUILD_DIR)/main $(s) < $(DATA_LINK)')

$(BUILD_DIR)/Makefile: CMakeLists.txt
	cmake -B $(BUILD_DIR) -S . -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_BUILD_TYPE=Release

$(DEBUG_DIR)/Makefile: CMakeLists.txt
	cmake -B $(DEBUG_DIR) -S . -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_BUILD_TYPE=Debug \
		-DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"

build: $(BUILD_DIR)/Makefile
	cmake --build $(BUILD_DIR)

debug: $(DEBUG_DIR)/Makefile
	cmake --build $(DEBUG_DIR)

$(DATA_LINK):
	@echo "error: $(DATA_LINK) not found -- run 'make set_input INPUT=sample' or 'make set_input INPUT=input' first" >&2
	@exit 1

run: build $(DATA_LINK)
	./$(BUILD_DIR)/main $(SOLVER) < $(DATA_LINK)

perf: build $(DATA_LINK)
	perf record -g --call-graph dwarf -o perf.data -- ./$(BUILD_DIR)/main $(SOLVER) $(REPS) < $(DATA_LINK)
	perf report -i perf.data

strace: build $(DATA_LINK)
	strace -c ./$(BUILD_DIR)/main $(SOLVER) < $(DATA_LINK)

set_input:
	ln -sf ../$(INPUT).in $(DATA_LINK)

clean:
	rm -rf $(BUILD_DIR) $(DEBUG_DIR)
