#include "AuditModule.h"

namespace AuditModule {
    bool needsReplacement(const Device& d) {
        return (!d.isWorking) || (d.yearsInUse >= MAX_SERVICE_YEARS);
    }

    int countForWriteOff(const std::vector<Device>& list) {
        int count = 0;
        for (const auto& d : list) {
            if (needsReplacement(d)) {
                count++;
            }
        }
        return count;
    }
}
