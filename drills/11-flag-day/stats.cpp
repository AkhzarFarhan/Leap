#include "ue_stats.hpp"

namespace leap {

void record_grant(UeStats& stats, std::uint8_t cell, std::uint32_t bytes, bool retransmission) {
    ++stats.dl_grants;
    if (retransmission) {
        ++stats.harq_retx;
        return;
    }
    stats.dl_bytes += bytes;
#if LEAP_ENABLE_CA
    stats.per_cell_bytes[cell % stats.per_cell_bytes.size()] += bytes;
#else
    (void)cell;
#endif
}

}  // namespace leap
