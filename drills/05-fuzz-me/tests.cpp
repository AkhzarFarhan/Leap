#include <cstdio>
#include <cstdlib>
#include <vector>

#include "mac_pdu.hpp"

using namespace leap::mac;

#define CHECK(cond)                                                          \
    do {                                                                     \
        if (!(cond)) {                                                       \
            std::fprintf(stderr, "%s:%d: CHECK failed: %s\n", __FILE__, __LINE__, #cond); \
            std::exit(1);                                                    \
        }                                                                    \
    } while (0)

static void test_ce_sdu_padding() {
    // TA command CE | SDU on LCID 4 (8-bit L = 3) | padding
    const std::vector<std::uint8_t> pdu = {61, 0x1F, 0x04, 0x03, 0xAA, 0xBB, 0xCC, 63, 0, 0, 0};
    SubPdu out[8];
    const ParseResult r = parse_dl_mac_pdu(pdu.data(), pdu.size(), out, 8);
    CHECK(r.status == ParseStatus::ok);
    CHECK(r.count == 2);
    CHECK(out[0].lcid == 61 && out[0].length == 1 && out[0].payload[0] == 0x1F);
    CHECK(out[1].lcid == 4 && out[1].length == 3 && out[1].payload[2] == 0xCC);
}

static void test_long_length() {
    // SDU on LCID 5 with 16-bit L = 300
    std::vector<std::uint8_t> pdu = {0x40 | 5, 0x01, 0x2C};
    pdu.resize(3 + 300, 0x5A);
    SubPdu out[4];
    const ParseResult r = parse_dl_mac_pdu(pdu.data(), pdu.size(), out, 4);
    CHECK(r.status == ParseStatus::ok);
    CHECK(r.count == 1);
    CHECK(out[0].lcid == 5 && out[0].length == 300);
}

static void test_truncated_sdu() {
    const std::vector<std::uint8_t> pdu = {0x04, 0x10, 0x01, 0x02};  // claims 16 bytes, has 2
    SubPdu out[4];
    const ParseResult r = parse_dl_mac_pdu(pdu.data(), pdu.size(), out, 4);
    CHECK(r.status == ParseStatus::truncated);
}

static void test_reserved_lcid() {
    const std::vector<std::uint8_t> pdu = {40, 0x00};
    SubPdu out[4];
    CHECK(parse_dl_mac_pdu(pdu.data(), pdu.size(), out, 4).status == ParseStatus::reserved_lcid);
}

int main() {
    test_ce_sdu_padding();
    test_long_length();
    test_truncated_sdu();
    test_reserved_lcid();
    std::puts("all tests passed");
    return 0;
}
