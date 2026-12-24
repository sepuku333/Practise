#include "SearchModule.h"

namespace SearchModule {
    std::vector<Device> findByDepartment(const std::vector<Device>& list, const std::string& dept) {
        std::vector<Device> result;
        for (const auto& d : list) {
            if (d.department == dept) {
                result.push_back(d);
            }
        }
        return result;
    }

    std::vector<Device> getBrokenDevices(const std::vector<Device>& list) {
        std::vector<Device> result;
        for (const auto& d : list) {
            if (!d.isWorking) {
                result.push_back(d);
            }
        }
        return result;
    }
}
