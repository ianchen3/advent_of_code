cmake_minimum_required(VERSION 3.19)
project(day8_parlay)

add_subdirectory(../../../parlaylib parlaylib_build)

# Globbed so adding a solver (e.g. boruvkas.cpp) needs no edit here and no
# matching edit in the Makefile. CONFIGURE_DEPENDS re-globs at build time.
file(GLOB SOURCES CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/*.cpp)

add_executable(main ${SOURCES})
target_link_libraries(main PRIVATE parlay)
target_compile_features(main PRIVATE cxx_std_23)
