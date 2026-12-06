#include <array>
#include <cstdint>
#include <cstdio>
#include <deque>

namespace leap {

constexpr std::uint32_t kSlotsPerFrame = 20;  // numerology 1 (30 kHz SCS)
constexpr std::uint32_t kNumSfn = 1024;
constexpr std::uint32_t kSlotWrap = kSlotsPerFrame * kNumSfn;  // 20480 slots = 10.24 s
constexpr std::uint32_t kK1 = 4;                               // PDSCH -> HARQ-ACK delay
constexpr std::uint32_t kNumHarq = 16;
constexpr std::uint32_t kNumUes = 8;

class SlotPoint {
public:
    constexpr SlotPoint() = default;
    constexpr explicit SlotPoint(std::uint32_t count) : count_(count % kSlotWrap) {}

    constexpr std::uint32_t sfn() const { return count_ / kSlotsPerFrame; }
    constexpr std::uint32_t slot() const { return count_ % kSlotsPerFrame; }
    constexpr std::uint32_t count() const { return count_; }

    constexpr SlotPoint operator+(std::uint32_t n) const { return SlotPoint(count_ + n); }
    constexpr std::uint32_t operator-(SlotPoint rhs) const { return count_ - rhs.count_; }
    constexpr SlotPoint& operator++() {
        count_ = (count_ + 1) % kSlotWrap;
        return *this;
    }

    friend constexpr bool operator==(SlotPoint, SlotPoint) = default;
    friend constexpr bool operator<(SlotPoint a, SlotPoint b) { return a.count_ < b.count_; }
    friend constexpr bool operator>=(SlotPoint a, SlotPoint b) { return !(a < b); }

private:
    std::uint32_t count_ = 0;
};

struct Feedback {
    SlotPoint arrives_at;
    std::uint32_t ue;
    std::uint32_t harq;
    bool ack;
};

// Emulated PHY: delivers HARQ-ACK exactly K1 slots after the PDSCH.
class PhyEmulator {
public:
    void transmit(SlotPoint now, std::uint32_t ue, std::uint32_t harq) {
        const bool ack = ((now.count() * 7u + ue * 13u + harq) % 10u) != 0u;  // ~10% BLER
        pending_.push_back(Feedback{now + kK1, ue, harq, ack});
    }

    // Returns the feedback for (ue, harq) if the PHY has delivered it by `now`.
    const Feedback* poll(SlotPoint now, std::uint32_t ue, std::uint32_t harq) {
        for (Feedback& f : pending_) {
            if (f.ue == ue && f.harq == harq && f.arrives_at == now) {
                delivered_ = f;
                return &delivered_;
            }
        }
        return nullptr;
    }

    void retire(SlotPoint now) {
        while (!pending_.empty() && pending_.front().arrives_at == now) {
            pending_.pop_front();
        }
    }

private:
    std::deque<Feedback> pending_;
    Feedback delivered_{};
};

struct HarqProcess {
    bool busy = false;
    SlotPoint tx_slot;
    SlotPoint feedback_due;
};

struct Kpi {
    std::uint64_t new_tx = 0;
    std::uint64_t acks = 0;
    std::uint64_t nacks = 0;
    std::uint64_t protocol_errors = 0;  // feedback expected but PHY had none
    std::uint64_t rtt_sum = 0;
    std::uint64_t rtt_samples = 0;
};

class MacScheduler {
public:
    explicit MacScheduler(PhyEmulator& phy) : phy_(phy) {}

    void run_slot(SlotPoint now) {
        // 1. Harvest HARQ feedback that is due.
        for (std::uint32_t ue = 0; ue < kNumUes; ++ue) {
            for (std::uint32_t h = 0; h < kNumHarq; ++h) {
                HarqProcess& p = harq_[ue][h];
                if (!p.busy || !(now >= p.feedback_due)) {
                    continue;
                }
                const Feedback* fb = phy_.poll(now, ue, h);
                if (fb == nullptr) {
                    ++kpi_.protocol_errors;
                    p.busy = false;
                    continue;
                }
                kpi_.rtt_sum += now - p.tx_slot;
                ++kpi_.rtt_samples;
                fb->ack ? ++kpi_.acks : ++kpi_.nacks;
                p.busy = false;
            }
        }
        phy_.retire(now);

        // 2. New transmissions: one UE per slot, round robin, first free HARQ process.
        const std::uint32_t ue = rr_next_++ % kNumUes;
        for (std::uint32_t h = 0; h < kNumHarq; ++h) {
            HarqProcess& p = harq_[ue][h];
            if (!p.busy) {
                p.busy = true;
                p.tx_slot = now;
                p.feedback_due = now + kK1;
                phy_.transmit(now, ue, h);
                ++kpi_.new_tx;
                break;
            }
        }
    }

    Kpi take_kpi() {
        Kpi k = kpi_;
        kpi_ = {};
        return k;
    }

private:
    PhyEmulator& phy_;
    std::array<std::array<HarqProcess, kNumHarq>, kNumUes> harq_{};
    std::uint32_t rr_next_ = 0;
    Kpi kpi_{};
};

}  // namespace leap

int main() {
    using namespace leap;
    PhyEmulator phy;
    MacScheduler mac(phy);

    constexpr std::uint32_t kSlotsPerSecond = 2000;
    constexpr std::uint32_t kSeconds = 32;
    SlotPoint now;

    std::printf("%6s %8s %8s %8s %10s %12s\n", "t[s]", "new_tx", "ack", "nack", "proto_err", "avg_rtt");
    for (std::uint32_t sec = 1; sec <= kSeconds; ++sec) {
        for (std::uint32_t i = 0; i < kSlotsPerSecond; ++i) {
            mac.run_slot(now);
            ++now;
        }
        const Kpi k = mac.take_kpi();
        const double avg_rtt = k.rtt_samples ? static_cast<double>(k.rtt_sum) / static_cast<double>(k.rtt_samples) : 0.0;
        std::printf("%6u %8llu %8llu %8llu %10llu %12.1f\n", sec, static_cast<unsigned long long>(k.new_tx),
                    static_cast<unsigned long long>(k.acks), static_cast<unsigned long long>(k.nacks),
                    static_cast<unsigned long long>(k.protocol_errors), avg_rtt);
    }
    return 0;
}
