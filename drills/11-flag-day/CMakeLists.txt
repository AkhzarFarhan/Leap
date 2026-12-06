cmake_minimum_required(VERSION 3.20)
project(drill11_flag_day CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()

# The stats team turned on Carrier Aggregation support in their library.
add_library(leap_stats STATIC stats.cpp)
target_include_directories(leap_stats PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_definitions(leap_stats PRIVATE LEAP_ENABLE_CA=1)

add_executable(flag_day main.cpp)
target_link_libraries(flag_day PRIVATE leap_stats)
