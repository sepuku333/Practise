#pragma once
#include <string>
#include "contracts.hpp"

namespace taskflow {
    class CsvStorage : public IStorage {
        std::string path_;
    public:
        explicit CsvStorage(std::string path) : path_(std::move(path)) {}
        bool save_all(const std::vector<Task>& tasks) override;
        std::vector<Task> load_all() override;
    };
}
