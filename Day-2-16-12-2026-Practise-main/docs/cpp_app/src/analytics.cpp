#include "analytics.hpp"
#include <cmath>

namespace taskflow {

SummaryReport build_summary(const std::vector<Task>& tasks) {
    SummaryReport report;
    report.total = tasks.size();

    for (const auto& t : tasks) {
        if (t.is_done) {
            report.done++;
        }
        report.by_priority[t.priority]++;
    }

    if (report.total > 0) {
        double raw = (static_cast<double>(report.done) / report.total) * 100.0;
        report.completion_rate = std::round(raw * 10.0) / 10.0;
    }

    return report;
}

} // namespace taskflow
