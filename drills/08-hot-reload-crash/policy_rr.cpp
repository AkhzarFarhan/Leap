#include <cstdio>

#include "policy_api.hpp"

namespace {

class RoundRobin final : public leap::SchedulerPolicy {
public:
    RoundRobin() { std::printf("  [rr] constructed\n"); }
    ~RoundRobin() override { std::printf("  [rr] destroyed\n"); }
    const char* name() const override { return "round-robin"; }
    double metric(double, double) const override { return 1.0; }
};

}  // namespace

extern "C" leap::SchedulerPolicy* leap_create_policy() { return new RoundRobin(); }
