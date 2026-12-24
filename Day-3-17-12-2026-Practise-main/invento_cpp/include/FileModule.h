#pragma once
#include <vector>
#include <string>
#include "Device.h"

namespace FileModule {
    bool saveToFile(const std::vector<Device>& list, const std::string& filename);
    std::vector<Device> loadFromFile(const std::string& filename);
}
