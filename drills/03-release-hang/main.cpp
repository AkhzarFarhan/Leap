#include <chrono>
#include <cstdint>
#include <cstdio>
#include <thread>

namespace {

bool g_running = true;
std::uint64_t g_slots_processed = 0;
std::uint64_t g_bytes_scheduled = 0;

// Stand-in for one slot of scheduling work on a 273-PRB carrier.
std::uint64_t schedule_one_slot(std::uint64_t slot) {
    std::uint64_t bytes = 0;
    for (std::uint32_t prb = 0; prb < 273; ++prb) {
        bytes += (slot * 31u + prb * 37u) % 113u;
    }
    return bytes;
}

void slot_worker() {
    std::uint64_t slot = 0;
    while (g_running) {
        g_bytes_scheduled += schedule_one_slot(slot++);
        ++g_slots_processed;
    }
}

void stats_reporter() {
    using namespace std::chrono_literals;
    for (int i = 0; i < 5; ++i) {
        std::this_thread::sleep_for(20ms);
        std::printf("slots=%llu bytes=%llu\n", static_cast<unsigned long long>(g_slots_processed),
                    static_cast<unsigned long long>(g_bytes_scheduled));
        std::fflush(stdout);
    }
}

}  // namespace

int main() {
    std::thread worker(slot_worker);
    std::thread reporter(stats_reporter);
    reporter.join();
    std::puts("stopping...");
    g_running = false;
    worker.join();
    std::puts("clean shutdown");
    return 0;
}
