#pragma once

#include <cstddef>
#include <map>
#include <vector>
#include "models.hpp"

namespace taskflow {

struct SummaryReport {
    std::size_t total = 0;
    std::size_t done = 0;
    double completion_rate = 0.0;
    std::map<int, int> by_priority;
};

SummaryReport build_summary(const std::vector<Task>& tasks);

} // namespace taskflow
