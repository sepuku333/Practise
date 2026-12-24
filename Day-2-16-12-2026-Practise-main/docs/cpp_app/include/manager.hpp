#pragma once
#include <memory>
#include <unordered_map>
#include <functional>
#include "contracts.hpp"

namespace taskflow {
    using EventHook = std::function<void(const std::string&, const Task&)>;

    class TaskManager {
        std::unique_ptr<IStorage> storage_;
        std::unordered_map<int, Task> tasks_;
        std::vector<EventHook> hooks_;
        int next_id_ = 1;
        void emit(const std::string& ev, const Task& t);
    public:
        explicit TaskManager(std::unique_ptr<IStorage> storage);
        void on_event(EventHook hook) { hooks_.push_back(std::move(hook)); }
        Task add_task(const std::string& title, int priority);
        Task complete_task(int id);
        void delete_task(int id);
        std::vector<Task> get_all() const;
    };
}
