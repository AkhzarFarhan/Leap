#include <array>
#include <cstdint>
#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

namespace leap {

constexpr std::uint8_t kMaxCells = 16;

class ConfigError : public std::runtime_error {
public:
    using std::runtime_error::runtime_error;
};

struct LogicalChannelConfig {
    std::uint8_t lcid = 0;
    std::uint8_t priority = 0;
    std::uint32_t buffer_limit_bytes = 0;
};

struct UeReconfiguration {
    std::uint8_t max_layers = 1;
    std::vector<std::uint8_t> scells;
    std::vector<LogicalChannelConfig> logical_channels;
};

struct LogicalChannel {
    std::uint8_t lcid = 0;
    std::uint8_t priority = 0;
    std::uint32_t buffer_limit_bytes = 0;
    std::uint32_t queued_bytes = 0;
};

struct HarqEntity {
    explicit HarqEntity(std::uint8_t cell) : cell_id(cell) {}
    std::uint8_t cell_id;
    std::array<std::uint8_t, 16> tx_count{};
};

class UeContext {
public:
    UeContext(std::uint16_t rnti, std::uint8_t pcell) : rnti_(rnti) {
        serving_cells_.push_back(pcell);
        harq_.push_back(new HarqEntity(pcell));
        lcs_ = new LogicalChannel[1]{LogicalChannel{1, 1, 100'000, 0}};  // SRB1
        n_lcs_ = 1;
    }

    ~UeContext() {
        delete[] lcs_;
        for (HarqEntity* h : harq_) {
            delete h;
        }
    }

    // Applies a reconfiguration from O&M. Throws ConfigError if the request is invalid.
    void reconfigure(const UeReconfiguration& rc) {
        if (rc.max_layers == 0 || rc.max_layers > 2) {
            throw ConfigError("max_layers must be 1 or 2");
        }
        max_layers_ = rc.max_layers;

        // Rebuild the SCell list (index 0 is always the PCell).
        for (std::size_t i = 1; i < harq_.size(); ++i) {
            delete harq_[i];
        }
        harq_.resize(1);
        serving_cells_.resize(1);
        for (const std::uint8_t sc : rc.scells) {
            auto* entity = new HarqEntity(sc);
            if (sc == serving_cells_[0] || sc >= kMaxCells) {
                throw ConfigError("invalid SCell " + std::to_string(sc));
            }
            serving_cells_.push_back(sc);
            harq_.push_back(entity);
        }

        // Rebuild logical channels.
        delete[] lcs_;
        lcs_ = new LogicalChannel[rc.logical_channels.size()];
        n_lcs_ = rc.logical_channels.size();
        for (std::size_t i = 0; i < rc.logical_channels.size(); ++i) {
            const LogicalChannelConfig& c = rc.logical_channels[i];
            if (c.lcid == 0 || c.lcid > 32) {
                throw ConfigError("invalid LCID " + std::to_string(c.lcid));
            }
            if (c.priority == 0 || c.priority > 16) {
                throw ConfigError("invalid priority " + std::to_string(c.priority) + " for LCID " + std::to_string(c.lcid));
            }
            lcs_[i] = LogicalChannel{c.lcid, c.priority, c.buffer_limit_bytes, 0};
        }
    }

    void dump() const {
        std::printf("  UE 0x%04x layers=%u cells=[", static_cast<unsigned>(rnti_), static_cast<unsigned>(max_layers_));
        for (std::size_t i = 0; i < serving_cells_.size(); ++i) {
            std::printf("%s%u%s", i ? " " : "", static_cast<unsigned>(serving_cells_[i]), i == 0 ? "(P)" : "");
        }
        std::printf("] lcs=[");
        for (std::size_t i = 0; i < n_lcs_; ++i) {
            std::printf("%s%u/p%u", i ? " " : "", static_cast<unsigned>(lcs_[i].lcid), static_cast<unsigned>(lcs_[i].priority));
        }
        std::printf("]\n");
    }

    std::uint16_t rnti() const { return rnti_; }

private:
    std::uint16_t rnti_;
    std::uint8_t max_layers_ = 1;
    std::vector<std::uint8_t> serving_cells_;
    std::vector<HarqEntity*> harq_;
    LogicalChannel* lcs_ = nullptr;
    std::size_t n_lcs_ = 0;
};

}  // namespace leap

int main() {
    using namespace leap;
    std::vector<std::unique_ptr<UeContext>> ues;
    ues.push_back(std::make_unique<UeContext>(0x4601, 0));
    ues.push_back(std::make_unique<UeContext>(0x4602, 0));

    struct Command {
        std::size_t ue;
        UeReconfiguration rc;
    };
    const std::vector<Command> commands = {
        {0, {2, {1, 2}, {{1, 1, 100'000}, {4, 8, 2'000'000}}}},           // valid
        {1, {1, {1}, {{1, 1, 100'000}, {5, 9, 1'000'000}}}},               // valid
        {0, {1, {3, 0}, {{1, 1, 100'000}}}},                               // invalid: SCell == PCell
        {1, {2, {2}, {{1, 1, 100'000}, {4, 10, 500'000}, {6, 0, 1}}}},     // invalid: priority 0
    };

    std::puts("O&M: applying reconfigurations");
    for (const Command& cmd : commands) {
        UeContext& ue = *ues[cmd.ue];
        try {
            ue.reconfigure(cmd.rc);
            std::printf("  UE 0x%04x: reconfiguration applied\n", static_cast<unsigned>(ue.rnti()));
        } catch (const ConfigError& e) {
            std::printf("  UE 0x%04x: reconfiguration REJECTED (%s) - configuration unchanged\n",
                        static_cast<unsigned>(ue.rnti()), e.what());
        }
    }

    std::puts("Scheduler view of UE contexts:");
    for (const auto& ue : ues) {
        ue->dump();
    }
    return 0;
}
