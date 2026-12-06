#include "mac_pdu.hpp"

#include <arpa/inet.h>

namespace leap::mac {
namespace {

int fixed_ce_length(std::uint8_t lcid) {
    switch (lcid) {
        case kLcidScellActivation1Octet:
            return 1;
        case kLcidTimingAdvanceCommand:
            return 1;
        case kLcidUeContentionResolutionId:
            return 6;
        default:
            return -1;
    }
}

bool is_logical_channel(std::uint8_t lcid) { return lcid >= 1 && lcid <= kLcidMaxLogicalChannel; }

}  // namespace

ParseResult parse_dl_mac_pdu(const std::uint8_t* pdu, std::size_t size, SubPdu* out, std::size_t max_out) {
    std::size_t off = 0;
    std::size_t n = 0;
    while (off < size) {
        const std::uint8_t lcid = pdu[off] & 0x3F;
        if (lcid == kLcidPadding) {
            break;
        }
        if (n == max_out) {
            return {ParseStatus::too_many_subpdus, n};
        }

        std::size_t header_len = 0;
        std::uint16_t length = 0;
        if (const int ce_len = fixed_ce_length(lcid); ce_len >= 0) {
            header_len = 1;
            length = static_cast<std::uint16_t>(ce_len);
        } else if (is_logical_channel(lcid)) {
            const bool long_length = (pdu[off] & 0x40) != 0;
            if (long_length) {
                header_len = 3;
                length = ntohs(*reinterpret_cast<const std::uint16_t*>(pdu + off + 1));
            } else {
                header_len = 2;
                length = pdu[off + 1];
            }
        } else {
            return {ParseStatus::reserved_lcid, n};
        }

        const std::uint16_t end = static_cast<std::uint16_t>(off + header_len + length);
        if (end > size) {
            return {ParseStatus::truncated, n};
        }
        out[n++] = SubPdu{lcid, length, pdu + off + header_len};
        off = end;
    }
    return {ParseStatus::ok, n};
}

}  // namespace leap::mac
