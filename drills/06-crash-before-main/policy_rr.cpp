#include "registry.hpp"

namespace leap {
namespace {

class RoundRobin final : public SchedulerPolicy {
public:
    const char* name() const override { return "rr"; }
    double metric(double, double) const override { return 1.0; }
};

const bool registered = register_policy("rr", [] { return std::make_unique<RoundRobin>(); });

}  // namespace
}  // namespace leap
