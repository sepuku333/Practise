#pragma once
#include <vector>
#include "models.hpp"

namespace taskflow {
    class IStorage {
    public:
        virtual ~IStorage() = default;
        virtual bool save_all(const std::vector<Task>& tasks) = 0;
        virtual std::vector<Task> load_all() = 0;
    };
}
