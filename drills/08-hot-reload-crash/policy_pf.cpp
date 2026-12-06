#include <cstdio>

#include "policy_api.hpp"

namespace {

class ProportionalFair final : public leap::SchedulerPolicy {
public:
    ProportionalFair() { std::printf("  [pf] constructed\n"); }
    ~ProportionalFair() override { std::printf("  [pf] destroyed\n"); }
    const char* name() const override { return "proportional-fair"; }
    double metric(double inst, double avg) const override { return inst / (avg > 1e-9 ? avg : 1e-9); }
};

}  // namespace

extern "C" leap::SchedulerPolicy* leap_create_policy() { return new ProportionalFair(); }
