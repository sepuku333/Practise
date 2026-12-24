#include "Inventory.h"

void Inventory::addDevice(const std::string& name, const std::string& dept, int years, bool working) {
    devices.push_back({nextId++, name, dept, years, working});
}

const std::vector<Device>& Inventory::getAll() const {
    return devices;
}
