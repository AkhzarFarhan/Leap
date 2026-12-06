#include <dlfcn.h>

#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>

#include "policy_api.hpp"

namespace leap {

class DynamicLibrary {
public:
    DynamicLibrary() = default;
    explicit DynamicLibrary(const std::string& path) : handle_(dlopen(path.c_str(), RTLD_NOW | RTLD_LOCAL)) {
        if (handle_ == nullptr) {
            throw std::runtime_error(dlerror());
        }
    }
    ~DynamicLibrary() { reset(); }

    DynamicLibrary(const DynamicLibrary&) = delete;
    DynamicLibrary& operator=(const DynamicLibrary&) = delete;
    DynamicLibrary(DynamicLibrary&& other) noexcept : handle_(std::exchange(other.handle_, nullptr)) {}
    DynamicLibrary& operator=(DynamicLibrary&& other) noexcept {
        if (this != &other) {
            reset();
            handle_ = std::exchange(other.handle_, nullptr);
        }
        return *this;
    }

    template <typename Fn>
    Fn symbol(const char* name) const {
        void* sym = dlsym(handle_, name);
        if (sym == nullptr) {
            throw std::runtime_error(std::string("missing symbol: ") + name);
        }
        return reinterpret_cast<Fn>(sym);
    }

private:
    void reset() noexcept {
        if (handle_ != nullptr) {
            dlclose(handle_);
            handle_ = nullptr;
        }
    }
    void* handle_ = nullptr;
};

// Owns the scheduling policy of one cell; supports hot reload at a slot boundary.
class PolicySlot {
public:
    void load(const std::string& path) {
        DynamicLibrary lib(path);
        const auto create = lib.symbol<SchedulerPolicy* (*)()>("leap_create_policy");
        library_ = std::move(lib);
        policy_.reset(create());
        std::printf("  policy now: %s\n", policy_->name());
    }

    const SchedulerPolicy& policy() const { return *policy_; }

private:
    std::unique_ptr<SchedulerPolicy> policy_;
    DynamicLibrary library_;
};

}  // namespace leap

int main() {
    std::setvbuf(stdout, nullptr, _IOLBF, 0);
    leap::PolicySlot cell0;

    std::puts("boot: loading PF");
    cell0.load(LEAP_PF_PLUGIN);
    for (int slot = 0; slot < 3; ++slot) {
        std::printf("  slot %d metric=%.2f\n", slot, cell0.policy().metric(10.0 + slot, 4.0));
    }

    std::puts("O&M: hot-reloading cell 0 to RR");
    cell0.load(LEAP_RR_PLUGIN);
    for (int slot = 3; slot < 6; ++slot) {
        std::printf("  slot %d metric=%.2f\n", slot, cell0.policy().metric(10.0 + slot, 4.0));
    }

    std::puts("shutdown");
    return 0;
}
