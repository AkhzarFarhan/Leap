#include <array>
#include <cstdint>
#include <cstdio>

#include "ue_stats.hpp"

int main() {
    constexpr std::size_t kNumUes = 4;
    std::array<leap::UeStats, kNumUes> stats{};

    // 1000 slots: every UE gets one grant per slot; every 10th grant is a retransmission.
    std::uint64_t expected_bytes = 0;
    for (std::uint32_t slot = 0; slot < 1000; ++slot) {
        for (std::size_t ue = 0; ue < kNumUes; ++ue) {
            const bool retx = (slot % 10) == ue;
            const std::uint32_t bytes = 1000u * static_cast<std::uint32_t>(ue + 1);
            leap::record_grant(stats[ue], static_cast<std::uint8_t>(slot % 2), bytes, retx);
            if (!retx) {
                expected_bytes += bytes;
            }
        }
    }

    std::uint64_t total_bytes = 0;
    std::printf("%4s %12s %10s %10s\n", "UE", "dl_bytes", "grants", "retx");
    for (std::size_t ue = 0; ue < kNumUes; ++ue) {
        std::printf("%4zu %12llu %10u %10u\n", ue, static_cast<unsigned long long>(stats[ue].dl_bytes),
                    stats[ue].dl_grants, stats[ue].harq_retx);
        total_bytes += stats[ue].dl_bytes;
    }
    std::printf("total dl_bytes=%llu expected=%llu\n", static_cast<unsigned long long>(total_bytes),
                static_cast<unsigned long long>(expected_bytes));
    return 0;
}
