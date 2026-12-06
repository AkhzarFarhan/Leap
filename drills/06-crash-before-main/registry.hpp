#pragma once

#include <functional>
#include <memory>
#include <string>
#include <vector>

namespace leap {

class SchedulerPolicy {
public:
    virtual ~SchedulerPolicy() = default;
    virtual const char* name() const = 0;
    virtual double metric(double inst_rate_mbps, double avg_rate_mbps) const = 0;
};

using PolicyFactory = std::function<std::unique_ptr<SchedulerPolicy>()>;

bool register_policy(const std::string& name, PolicyFactory factory);
std::unique_ptr<SchedulerPolicy> create_policy(const std::string& name);
std::vector<std::string> registered_policies();

}  // namespace leap
