#pragma once
#include <stdexcept>
#include <string>

namespace taskflow {
    class TaskFlowError : public std::runtime_error {
    public: explicit TaskFlowError(const std::string& m) : std::runtime_error(m) {}
    };
    class ValidationError : public TaskFlowError {
    public: explicit ValidationError(const std::string& m) : TaskFlowError(m) {}
    };
    class TaskNotFoundError : public TaskFlowError {
    public: explicit TaskNotFoundError(const std::string& m) : TaskFlowError(m) {}
    };
    class StorageError : public TaskFlowError {
    public: explicit StorageError(const std::string& m) : TaskFlowError(m) {}
    };
}
