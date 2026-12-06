cmake_minimum_required(VERSION 3.20)
project(drill06_missing_policy CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()

# Same sources, two products. The lab build and the field build differ only in
# how the build system happened to list the files.
add_executable(leap_sched_lab   main.cpp registry.cpp policy_rr.cpp policy_pf.cpp)
add_executable(leap_sched_field main.cpp policy_rr.cpp policy_pf.cpp registry.cpp)
