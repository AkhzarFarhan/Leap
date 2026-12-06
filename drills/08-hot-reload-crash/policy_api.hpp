#pragma once

#include <cstdint>

namespace leap {

class SchedulerPolicy {
public:
    virtual ~SchedulerPolicy() = default;
    virtual const char* name() const = 0;
    virtual double metric(double inst_rate_mbps, double avg_rate_mbps) const = 0;
};

}  // namespace leap

// Every plugin exports this factory.
extern "C" leap::SchedulerPolicy* leap_create_policy();
