#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace leap {

struct HarqProcess {
    std::uint8_t id = 0;
    std::uint8_t tx_count = 0;
    bool ndi = false;
    std::uint32_t tbs_bits = 0;
};

struct UeContext {
    std::uint16_t rnti = 0;
    std::array<HarqProcess, 16> harq{};
};

class CellScheduler {
public:
    explicit CellScheduler(std::size_t expected_ues) { ues_.reserve(expected_ues); }

    UeContext& admit(std::uint16_t rnti) {
        UeContext ue;
        ue.rnti = rnti;
        for (std::uint8_t h = 0; h < ue.harq.size(); ++h) {
            ue.harq[h].id = h;
        }
        ues_.push_back(ue);
        return ues_.back();
    }

    UeContext* find(std::uint16_t rnti) {
        for (UeContext& ue : ues_) {
            if (ue.rnti == rnti) {
                return &ue;
            }
        }
        return nullptr;
    }

    void new_transmission(UeContext& ue, std::uint8_t harq_id, std::uint32_t tbs_bits) {
        HarqProcess& p = ue.harq[harq_id];
        p.ndi = !p.ndi;
        p.tx_count = 1;
        p.tbs_bits = tbs_bits;
    }

    void on_harq_feedback(UeContext& ue, std::uint8_t harq_id, bool ack) {
        HarqProcess& p = ue.harq[harq_id];
        if (ack) {
            p.tx_count = 0;
            return;
        }
        retx_queue_.push_back(RetxEntry{&ue, &p});
    }

    void schedule_retransmissions(std::uint32_t slot) {
        for (const RetxEntry& e : retx_queue_) {
            ++e.proc->tx_count;
            std::printf("slot %5u  retx rnti=0x%04x harq=%2u tx=%u tbs=%u\n", slot,
                        static_cast<unsigned>(e.ue->rnti), static_cast<unsigned>(e.proc->id),
                        static_cast<unsigned>(e.proc->tx_count), e.proc->tbs_bits);
        }
        retx_queue_.clear();
    }

private:
    struct RetxEntry {
        UeContext* ue;
        HarqProcess* proc;
    };

    std::vector<UeContext> ues_;
    std::vector<RetxEntry> retx_queue_;
};

}  // namespace leap

int main() {
    using namespace leap;
    CellScheduler cell(/*expected_ues=*/4);

    std::uint16_t next_rnti = 0x4601;
    for (int i = 0; i < 4; ++i) {
        cell.admit(next_rnti++);
    }

    for (std::uint32_t slot = 0; slot < 40; ++slot) {
        // 1. Control plane: a new UE attaches every 10 slots (applied at slot start).
        if (slot % 10 == 5) {
            cell.admit(next_rnti++);
        }

        // 2. Retransmissions have priority over new data.
        cell.schedule_retransmissions(slot);

        // 3. New data: every 8 slots each UE gets a new TB on HARQ process (slot % 16).
        if (slot % 8 == 0) {
            for (std::uint16_t r = 0x4601; r < next_rnti; ++r) {
                if (UeContext* ue = cell.find(r)) {
                    cell.new_transmission(*ue, static_cast<std::uint8_t>(slot % 16), 8456u + r);
                }
            }
        }

        // 4. HARQ feedback for slot n arrives in slot n+4 (end of slot processing).
        //    UE 0x4602 is at the cell edge and always NACKs.
        if (slot % 8 == 4) {
            for (std::uint16_t r = 0x4601; r < next_rnti; ++r) {
                if (UeContext* ue = cell.find(r)) {
                    cell.on_harq_feedback(*ue, static_cast<std::uint8_t>((slot - 4) % 16), r != 0x4602);
                }
            }
        }
    }
    std::puts("done");
    return 0;
}
