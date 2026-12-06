#include <cstddef>
#include <cstdint>

#include "mac_pdu.hpp"

extern "C" int LLVMFuzzerTestOneInput(const std::uint8_t* data, std::size_t size) {
    leap::mac::SubPdu out[64];
    const leap::mac::ParseResult r = leap::mac::parse_dl_mac_pdu(data, size, out, 64);

    // Consume every payload byte, as the RLC layer would.
    volatile std::uint32_t checksum = 0;
    for (std::size_t i = 0; i < r.count; ++i) {
        for (std::uint16_t b = 0; b < out[i].length; ++b) {
            checksum = checksum + out[i].payload[b];
        }
    }
    return 0;
}
