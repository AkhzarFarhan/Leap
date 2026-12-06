#include <cstdio>

#include "registry.hpp"

int main(int argc, char** argv) {
    const std::string wanted = argc > 1 ? argv[1] : "pf";
    std::printf("registered policies:");
    for (const std::string& n : leap::registered_policies()) {
        std::printf(" %s", n.c_str());
    }
    std::printf("\n");

    const auto policy = leap::create_policy(wanted);
    if (!policy) {
        std::fprintf(stderr, "FATAL: unknown scheduler policy '%s' - cell not started\n", wanted.c_str());
        return 1;
    }
    std::printf("cell started with policy '%s', metric(10, 2) = %.2f\n", policy->name(), policy->metric(10.0, 2.0));
    return 0;
}
