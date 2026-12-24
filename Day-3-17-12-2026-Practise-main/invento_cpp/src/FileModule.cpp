#include "FileModule.h"
#include <fstream>
#include <sstream>

namespace FileModule {
    bool saveToFile(const std::vector<Device>& list, const std::string& filename) {
        std::ofstream out(filename);
        if (!out.is_open()) return false;
        for (const auto& d : list) {
            out << d.id << ";" << d.name << ";" << d.department << ";"
                << d.yearsInUse << ";" << (d.isWorking ? 1 : 0) << "\n";
        }
        return true;
    }

    std::vector<Device> loadFromFile(const std::string& filename) {
        std::vector<Device> result;
        std::ifstream in(filename);
        if (!in.is_open()) return result;

        std::string line;
        while (std::getline(in, line)) {
            if (line.empty()) continue;
            std::stringstream ss(line);
            std::string token;
            Device d{};

            if (!std::getline(ss, token, ';')) continue;
            d.id = std::stoi(token);

            if (!std::getline(ss, d.name, ';')) continue;
            if (!std::getline(ss, d.department, ';')) continue;

            if (!std::getline(ss, token, ';')) continue;
            d.yearsInUse = std::stoi(token);

            if (!std::getline(ss, token, ';')) continue;
            d.isWorking = (std::stoi(token) != 0);

            result.push_back(d);
        }
        return result;
    }
}
