#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <thread>
#include <vector>

namespace leap {

constexpr std::size_t kMaxCarriers = 8;

// KPIs for one component carrier; written only by that carrier's worker thread,
// read occasionally by the telemetry thread.
struct CarrierKpi {
    std::atomic<std::uint64_t> scheduled_bytes{0};
    std::atomic<std::uint64_t> scheduled_grants{0};
};

std::array<CarrierKpi, kMaxCarriers> g_kpi;

// Stand-in for the per-grant work of a carrier's scheduler.
void carrier_worker(std::size_t carrier, std::uint64_t grants) {
    CarrierKpi& kpi = g_kpi[carrier];
    std::uint64_t x = carrier + 1;
    for (std::uint64_t g = 0; g < grants; ++g) {
        x = x * 6364136223846793005ULL + 1442695040888963407ULL;
        kpi.scheduled_bytes.fetch_add(x >> 54, std::memory_order_relaxed);
        kpi.scheduled_grants.fetch_add(1, std::memory_order_relaxed);
    }
}

double run(std::size_t carriers, std::uint64_t grants_per_carrier) {
    const auto t0 = std::chrono::steady_clock::now();
    std::vector<std::thread> threads;
    threads.reserve(carriers);
    for (std::size_t c = 0; c < carriers; ++c) {
        threads.emplace_back(carrier_worker, c, grants_per_carrier);
    }
    for (std::thread& t : threads) {
        t.join();
    }
    const auto t1 = std::chrono::steady_clock::now();
    return std::chrono::duration<double>(t1 - t0).count();
}

}  // namespace leap

int main() {
    constexpr std::uint64_t kGrants = 20'000'000;
    const unsigned hw = std::thread::hardware_concurrency();
    std::printf("hardware threads: %u\n", hw);
    std::printf("%9s %12s %18s\n", "carriers", "wall [s]", "Mgrants/s total");
    for (std::size_t c = 1; c <= leap::kMaxCarriers && c <= hw; c *= 2) {
        const double s = leap::run(c, kGrants);
        std::printf("%9zu %12.3f %18.1f\n", c, s, static_cast<double>(c * kGrants) / s / 1e6);
    }
    std::printf("(each carrier does the same amount of work; ideal wall time is flat)\n");
    return 0;
}
