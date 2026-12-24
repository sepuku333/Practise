#include <iostream>
#include <sstream>
#include "storage.hpp"
#include "manager.hpp"
#include "exceptions.hpp"

int main() {
    using namespace taskflow;
    auto storage = std::make_unique<CsvStorage>("data/tasks.csv");
    TaskManager mgr(std::move(storage));
    mgr.on_event([](const std::string& ev, const Task& t) {
        std::cerr << "[LOG:" << ev << "] #" << t.id << " " << t.title << "\n";
    });
    std::cout << "TaskFlow C++ v1.0. Команды: add <prio> <title> | list | done <id> | del <id> | exit\n";
    std::string line;
    while (std::cout << "> " && std::getline(std::cin, line)) {
        std::stringstream ss(line);
        std::string cmd; ss >> cmd;
        if (cmd.empty()) continue;
        try {
            if (cmd == "exit") break;
            else if (cmd == "add") {
                int prio = 2; ss >> prio;
                std::string title; std::getline(ss, title);
                Task t = mgr.add_task(title, prio);
                std::cout << "[OK] Создана #" << t.id << "\n";
            } else if (cmd == "list") {
                for (const auto& t : mgr.get_all())
                    std::cout << "[" << (t.is_done ? "x" : " ") << "] #" << t.id << " (P" << t.priority << ") " << t.title << "\n";
            } else if (cmd == "done") {
                int id; ss >> id; mgr.complete_task(id); std::cout << "[OK] Выполнена #" << id << "\n";
            } else if (cmd == "del") {
                int id; ss >> id; mgr.delete_task(id); std::cout << "[OK] Удалена #" << id << "\n";
            }
        } catch (const TaskFlowError& e) {
            std::cout << "[Ошибка] " << e.what() << "\n";
        }
    }
    return 0;
}
