#include "validator.hpp"
#include "exceptions.hpp"

namespace taskflow {
    std::string validate_task(const std::string& title, int priority) {
        size_t first = title.find_first_not_of(" \t\n\r");
        if (first == std::string::npos) throw ValidationError("Название задачи пустое");
        size_t last = title.find_last_not_of(" \t\n\r");
        std::string clean = title.substr(first, last - first + 1);
        if (clean.size() < 3) throw ValidationError("Название должно быть от 3 символов");
        if (priority < 1 || priority > 4) throw ValidationError("Приоритет должен быть от 1 до 4");
        return clean;
    }
}
