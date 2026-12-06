#include <array>
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <memory>
#include <vector>

namespace leap {

struct AllocStats {
    std::uint64_t buffers_allocated = 0;
    std::uint64_t bytes_allocated = 0;
};
AllocStats g_alloc_stats;

// Soft-buffer for one HARQ process: holds the encoded TB for retransmission.
class TbBuffer {
public:
    explicit TbBuffer(std::size_t capacity) : data_(allocate(capacity)), capacity_(capacity) {}

    TbBuffer(const TbBuffer& other) : data_(allocate(other.capacity_)), capacity_(other.capacity_), size_(other.size_) {
        std::memcpy(data_.get(), other.data_.get(), size_);
    }

    TbBuffer(TbBuffer&& other) : data_(std::move(other.data_)), capacity_(other.capacity_), size_(other.size_) {
        other.capacity_ = 0;
        other.size_ = 0;
    }

    TbBuffer& operator=(TbBuffer other) noexcept {
        std::swap(data_, other.data_);
        std::swap(capacity_, other.capacity_);
        std::swap(size_, other.size_);
        return *this;
    }

    ~TbBuffer() = default;

    std::size_t capacity() const { return capacity_; }

private:
    static std::unique_ptr<std::byte[]> allocate(std::size_t n) {
        ++g_alloc_stats.buffers_allocated;
        g_alloc_stats.bytes_allocated += n;
        auto p = std::make_unique_for_overwrite<std::byte[]>(n);
        std::memset(p.get(), 0, n);  // fault the pages in now, not on the slot path
        return p;
    }

    std::unique_ptr<std::byte[]> data_;
    std::size_t capacity_ = 0;
    std::size_t size_ = 0;
};

constexpr std::size_t kNumHarq = 16;
constexpr std::size_t kSoftBufferBytes = 16 * 1024;

struct HarqProcess {
    TbBuffer buffer{kSoftBufferBytes};
    std::uint8_t tx_count = 0;
    bool ndi = false;
};

struct UeContext {
    explicit UeContext(std::uint16_t r) : rnti(r) {}
    std::uint16_t rnti;
    std::array<HarqProcess, kNumHarq> harq;
};

}  // namespace leap

int main() {
    using clock = std::chrono::steady_clock;
    std::vector<leap::UeContext> ues;

    std::printf("%8s %14s %16s %16s\n", "UEs", "batch [ms]", "expected [MiB]", "allocated [MiB]");
    std::uint16_t rnti = 0x4601;
    for (int batch = 0; batch < 8; ++batch) {
        const auto t0 = clock::now();
        for (int i = 0; i < 128; ++i) {
            ues.emplace_back(rnti++);
        }
        const auto t1 = clock::now();
        const double expected_mib =
            static_cast<double>(ues.size() * leap::kNumHarq * leap::kSoftBufferBytes) / (1024.0 * 1024.0);
        const double allocated_mib = static_cast<double>(leap::g_alloc_stats.bytes_allocated) / (1024.0 * 1024.0);
        std::printf("%8zu %14.2f %16.1f %16.1f\n", ues.size(),
                    std::chrono::duration<double, std::milli>(t1 - t0).count(), expected_mib, allocated_mib);
    }
    return 0;
}
