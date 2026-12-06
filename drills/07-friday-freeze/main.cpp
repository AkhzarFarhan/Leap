#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string_view>
#include <thread>

namespace leap {

struct UeContext {
    std::mutex mtx;
    std::uint16_t rnti = 0;
    std::uint32_t dl_buffer_bytes = 0;
    std::uint8_t max_layers = 1;
};

struct Cell {
    std::mutex mtx;
    std::uint32_t prbs_total = 273;
    std::uint32_t prbs_in_use = 0;
    std::uint32_t max_layers = 2;
    std::array<UeContext, 4> ues;
};

// Slot worker: schedules one UE per slot.
void schedule_slot(Cell& cell, std::uint32_t slot) {
    UeContext& ue = cell.ues[slot % cell.ues.size()];
    std::lock_guard ue_lock(ue.mtx);
    if (ue.dl_buffer_bytes == 0) {
        ue.dl_buffer_bytes = 50'000;  // traffic arrives
    }
    const std::uint32_t prbs = ue.dl_buffer_bytes > 10'000 ? 100 : 20;
    {
        std::lock_guard cell_lock(cell.mtx);
        cell.prbs_in_use = prbs;
    }
    ue.dl_buffer_bytes -= ue.dl_buffer_bytes > 10'000 ? 10'000 : ue.dl_buffer_bytes;
}

// O&M: operator changes a cell parameter, which must be propagated to every UE.
void reconfigure_cell(Cell& cell, std::uint32_t max_layers) {
    std::lock_guard cell_lock(cell.mtx);
    cell.max_layers = max_layers;
    for (UeContext& ue : cell.ues) {
        std::lock_guard ue_lock(ue.mtx);
        if (ue.max_layers > max_layers) {
            ue.max_layers = static_cast<std::uint8_t>(max_layers);
        }
    }
}

}  // namespace leap

int main(int argc, char** argv) {
    using namespace std::chrono_literals;
    // Usage: friday_freeze [reconfigurations] [--stress]
    //   --stress: no slot tick; the worker runs back-to-back slots (soak-test mode).
    std::uint32_t reconfigs = 20;
    bool stress = false;
    for (int i = 1; i < argc; ++i) {
        if (std::string_view(argv[i]) == "--stress") {
            stress = true;
        } else {
            reconfigs = static_cast<std::uint32_t>(std::atoi(argv[i]));
        }
    }

    leap::Cell cell;
    for (std::size_t i = 0; i < cell.ues.size(); ++i) {
        cell.ues[i].rnti = static_cast<std::uint16_t>(0x4601 + i);
    }

    std::atomic<bool> running{true};
    std::thread worker([&] {
        std::uint32_t slot = 0;
        while (running.load(std::memory_order_acquire)) {
            leap::schedule_slot(cell, slot++);
            if (!stress) {
                std::this_thread::sleep_for(500us);  // wait for the next slot tick
            }
        }
        std::printf("worker: processed %u slots\n", slot);
    });

    for (std::uint32_t i = 0; i < reconfigs; ++i) {
        leap::reconfigure_cell(cell, 1 + (i % 2));
        std::this_thread::sleep_for(1ms);
    }
    std::printf("O&M: applied %u reconfigurations\n", reconfigs);

    running.store(false, std::memory_order_release);
    worker.join();
    std::puts("clean shutdown");
    return 0;
}
