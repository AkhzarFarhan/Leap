cmake_minimum_required(VERSION 3.20)
project(drill08_hot_reload_crash CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()

add_library(policy_pf MODULE policy_pf.cpp)
add_library(policy_rr MODULE policy_rr.cpp)

add_executable(leap_host host.cpp)
target_link_libraries(leap_host PRIVATE ${CMAKE_DL_LIBS})
target_compile_definitions(leap_host PRIVATE
  LEAP_PF_PLUGIN="$<TARGET_FILE:policy_pf>"
  LEAP_RR_PLUGIN="$<TARGET_FILE:policy_rr>")
add_dependencies(leap_host policy_pf policy_rr)
