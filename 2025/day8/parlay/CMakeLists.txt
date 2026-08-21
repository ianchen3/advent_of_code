cmake_minimum_required(VERSION 3.19)
project(day8_parlay)

add_subdirectory(../../../parlaylib parlaylib_build)

add_executable(main main.cpp)
target_link_libraries(main PRIVATE parlay)
target_compile_features(main PRIVATE cxx_std_23)

set(VARIANT "" CACHE STRING "solve() variant to compile in, e.g. KRUSKAL_SEQ")
if(VARIANT)
  target_compile_definitions(main PRIVATE ${VARIANT})
endif()
