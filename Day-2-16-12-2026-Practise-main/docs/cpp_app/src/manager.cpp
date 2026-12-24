#include "manager.hpp"
#include "validator.hpp"
#include "exceptions.hpp"
#include <algorithm>

namespace taskflow {
    TaskManager::TaskManager(std::unique_ptr<IStorage> storage) : storage_(std::move(storage)) {
        for (const auto& t : storage_->load_all()) {
            tasks_[t.id] = t;
            if (t.id >= next_id_) next_id_ = t.id + 1;
        }
    }

    void TaskManager::emit(const std::string& ev, const Task& t) {
        for (const auto& h : hooks_) h(ev, t);
    }

    Task TaskManager::add_task(const std::string& title, int priority) {
        std::string clean = validate_task(title, priority);
        Task t{next_id_++, clean, priority, false};
        tasks_[t.id] = t;
        storage_->save_all(get_all());
        emit("ADDED", t);
        return t;
    }

    Task TaskManager::complete_task(int id) {
        auto it = tasks_.find(id);
        if (it == tasks_.end()) throw TaskNotFoundError("Задача #" + std::to_string(id) + " не найдена");
        it->second.is_done = true;
        storage_->save_all(get_all());
        emit("DONE", it->second);
        return it->second;
    }

    void TaskManager::delete_task(int id) {
        auto it = tasks_.find(id);
        if (it == tasks_.end()) throw TaskNotFoundError("Задача #" + std::to_string(id) + " не найдена");
        Task copy = it->second;
        tasks_.erase(it);
        storage_->save_all(get_all());
        emit("DELETED", copy);
    }

    std::vector<Task> TaskManager::get_all() const {
        std::vector<Task> out;
        out.reserve(tasks_.size());
        for (const auto& [id, t] : tasks_) out.push_back(t);
        std::sort(out.begin(), out.end(), [](const Task& a, const Task& b) { return a.id < b.id; });
        return out;
    }
}
