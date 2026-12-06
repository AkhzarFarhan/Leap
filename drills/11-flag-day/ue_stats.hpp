#pragma once

#include <array>
#include <cstdint>

#ifndef LEAP_ENABLE_CA
#define LEAP_ENABLE_CA 0
#endif

namespace leap {

struct UeStats {
    std::uint64_t dl_bytes = 0;
    std::uint32_t dl_grants = 0;
#if LEAP_ENABLE_CA
    std::array<std::uint64_t, 4> per_cell_bytes{};
#endif
    std::uint32_t harq_retx = 0;
};

void record_grant(UeStats& stats, std::uint8_t cell, std::uint32_t bytes, bool retransmission);

}  // namespace leap
