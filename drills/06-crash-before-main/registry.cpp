#include "registry.hpp"

#include <map>

namespace leap {

std::map<std::string, PolicyFactory> g_policy_registry;

bool register_policy(const std::string& name, PolicyFactory factory) {
    return g_policy_registry.emplace(name, std::move(factory)).second;
}

std::unique_ptr<SchedulerPolicy> create_policy(const std::string& name) {
    const auto it = g_policy_registry.find(name);
    return it == g_policy_registry.end() ? nullptr : it->second();
}

std::vector<std::string> registered_policies() {
    std::vector<std::string> names;
    for (const auto& [name, factory] : g_policy_registry) {
        names.push_back(name);
    }
    return names;
}

}  // namespace leap
