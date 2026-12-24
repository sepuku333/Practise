#pragma once
#include <string>

namespace taskflow {
    struct Task {
        int id = 0;
        std::string title;
        int priority = 2;
        bool is_done = false;
    };
}
