#include <cassert>
#include <iostream>
#include "analytics.hpp"
#include "exceptions.hpp"
#include "manager.hpp"

class MockStorage : public taskflow::IStorage {
public:
    std::vector<taskflow::Task> mem;
    bool save_all(const std::vector<taskflow::Task>& t) override { mem = t; return true; }
    std::vector<taskflow::Task> load_all() override { return mem; }
};

int main() {
    taskflow::TaskManager mgr(std::make_unique<MockStorage>());

    bool thrown = false;
    try {
        mgr.complete_task(999);
    } catch (const taskflow::TaskNotFoundError&) {
        thrown = true;
    }
    assert(thrown);

    auto empty_rep = taskflow::build_summary(mgr.get_all());
    assert(empty_rep.completion_rate == 0.0);

    auto t = mgr.add_task("Тест C++", 2);
    assert(t.id == 1);
    mgr.complete_task(1);

    auto rep = taskflow::build_summary(mgr.get_all());
    assert(rep.total == 1 && rep.done == 1 && rep.completion_rate == 100.0);

    std::cout << "Все C++ тесты пройдены успешно!\n";
    return 0;
}
