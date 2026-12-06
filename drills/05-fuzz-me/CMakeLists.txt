cmake_minimum_required(VERSION 3.20)
project(drill05_fuzz_me CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()

add_library(mac_pdu STATIC mac_pdu.cpp)
target_include_directories(mac_pdu PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})

add_executable(mac_pdu_tests tests.cpp)
target_link_libraries(mac_pdu_tests PRIVATE mac_pdu)

# libFuzzer target (Clang only). Think about what else it should be built with.
if(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_executable(fuzz_mac_pdu fuzz_mac_pdu.cpp mac_pdu.cpp)
  target_include_directories(fuzz_mac_pdu PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
  target_compile_options(fuzz_mac_pdu PRIVATE -fsanitize=fuzzer)
  target_link_options(fuzz_mac_pdu PRIVATE -fsanitize=fuzzer)
endif()
