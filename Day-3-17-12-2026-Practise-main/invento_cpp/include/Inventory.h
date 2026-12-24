#pragma once
#include <vector>
#include "Device.h"

class Inventory {
private:
    std::vector<Device> devices;
    int nextId = 1;
public:
    void addDevice(const std::string& name, const std::string& dept, int years, bool working);
    const std::vector<Device>& getAll() const;
};
