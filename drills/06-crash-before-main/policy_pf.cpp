#include "registry.hpp"

namespace leap {
namespace {

class ProportionalFair final : public SchedulerPolicy {
public:
    const char* name() const override { return "pf"; }
    double metric(double inst, double avg) const override { return inst / (avg > 1e-9 ? avg : 1e-9); }
};

const bool registered = register_policy("pf", [] { return std::make_unique<ProportionalFair>(); });

}  // namespace
}  // namespace leap
