#pragma once

#include <cstddef>
#include <cstdint>

namespace leap::mac {

// DL-SCH LCID values used by LEAP (modelled on TS 38.321 Table 6.2.1-1).
inline constexpr std::uint8_t kLcidMaxLogicalChannel = 32;
inline constexpr std::uint8_t kLcidScellActivation1Octet = 58;
inline constexpr std::uint8_t kLcidTimingAdvanceCommand = 61;
inline constexpr std::uint8_t kLcidUeContentionResolutionId = 62;
inline constexpr std::uint8_t kLcidPadding = 63;

struct SubPdu {
    std::uint8_t lcid = 0;
    std::uint16_t length = 0;
    const std::uint8_t* payload = nullptr;
};

enum class ParseStatus { ok, truncated, reserved_lcid, too_many_subpdus };

struct ParseResult {
    ParseStatus status = ParseStatus::ok;
    std::size_t count = 0;
};

// Parses an NR DL MAC PDU (sequence of MAC subPDUs, each with its own subheader).
// Writes at most `max_out` subPDUs to `out`. Padding (LCID 63) terminates parsing.
ParseResult parse_dl_mac_pdu(const std::uint8_t* pdu, std::size_t size, SubPdu* out, std::size_t max_out);

}  // namespace leap::mac
