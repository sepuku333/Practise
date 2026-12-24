#include <iostream>
#include <string>
#include "Inventory.h"
#include "SearchModule.h"
#include "AuditModule.h"
#include "FileModule.h"

void printDevices(const std::vector<Device>& list) {
    if (list.empty()) {
        std::cout << "Список пуст.\n";
        return;
    }
    for (const auto& d : list) {
        std::cout << "[" << d.id << "] " << d.name << " | " << d.department
                  << " | Лет: " << d.yearsInUse << " | Исправен: " << (d.isWorking ? "Да" : "Нет")
                  << "\n";
    }
}

int main() {
    Inventory inv;
    inv.addDevice("Ноутбук Lenovo", "Бухгалтерия", 4, true);
    inv.addDevice("Принтер HP", "Отдел кадров", 7, false);

    int choice = -1;
    while (choice != 0) {
        std::cout << "\n=== InventoCPP ===\n"
                  << "1. Показать все | 2. Поиск | 3. Аудит износа | 4. Сохранить в файл | 0. Выход\n"
                  << "Выбор: ";
        if (!(std::cin >> choice)) {
            std::cin.clear();
            std::cin.ignore(10000, '\n');
            continue;
        }

        if (choice == 1) {
            printDevices(inv.getAll());
        } else if (choice == 2) {
            std::cout << "1. По отделу | 2. Только неисправные: ";
            int sub;
            std::cin >> sub;
            if (sub == 1) {
                std::cout << "Введите отдел: ";
                std::string dept;
                std::getline(std::cin >> std::ws, dept);
                printDevices(SearchModule::findByDepartment(inv.getAll(), dept));
            } else if (sub == 2) {
                printDevices(SearchModule::getBrokenDevices(inv.getAll()));
            }
        } else if (choice == 3) {
            const auto& all = inv.getAll();
            int writeOffCount = AuditModule::countForWriteOff(all);
            std::cout << "Устройств к списанию: " << writeOffCount << "\n";
            for (const auto& d : all) {
                if (AuditModule::needsReplacement(d)) {
                    std::cout << "  - [" << d.id << "] " << d.name << " (" << d.department << ")\n";
                }
            }
        } else if (choice == 4) {
            std::cout << "Имя файла (например, devices.txt): ";
            std::string filename;
            std::cin >> filename;
            if (FileModule::saveToFile(inv.getAll(), filename)) {
                std::cout << "Реестр сохранён в " << filename << "\n";
                auto loaded = FileModule::loadFromFile(filename);
                std::cout << "Проверка чтения (загружено записей: " << loaded.size() << ").\n";
            } else {
                std::cout << "Ошибка открытия файла для записи.\n";
            }
        }
    }
    return 0;
}
