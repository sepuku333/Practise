using System;
using System.Diagnostics;

class TestProgram {
    static int passed = 0;
    static int failed = 0;

    static void Assert(bool condition, string testName) {
        if (condition) {
            Console.ForegroundColor = ConsoleColor.Green;
            Console.WriteLine("[OK]   " + testName);
            passed++;
        } else {
            Console.ForegroundColor = ConsoleColor.Red;
            Console.WriteLine("[FAIL] " + testName);
            failed++;
        }
        Console.ResetColor();
    }

    static string RunPs(string cmd) {
        var psi = new ProcessStartInfo("powershell", "-NoProfile -Command \"" + cmd + "\"") {
            RedirectStandardOutput = true, UseShellExecute = false, CreateNoWindow = true
        };
        var p = Process.Start(psi);
        string outStr = p.StandardOutput.ReadToEnd().Trim();
        p.WaitForExit();
        return outStr;
    }

    static void Main() {
        Console.WriteLine("=== Запуск модульных тестов C# (Program.cs) ===\n");

        // Тест 1: Определение процессора
        string cpu = RunPs("(Get-CimInstance Win32_Processor).Name");
        Assert(!string.IsNullOrEmpty(cpu) && cpu != "Unknown", "Определение модели CPU (" + cpu + ")");

        // Тест 2: Определение видеокарты
        string gpu = RunPs("(Get-CimInstance Win32_VideoController | Select-Object -Last 1).Name");
        Assert(!string.IsNullOrEmpty(gpu) && gpu != "Unknown", "Определение модели GPU (" + gpu + ")");

        // Тест 3: Корректность числового значения ОЗУ
        string ram = RunPs("[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)");
        int ramVal;
        Assert(int.TryParse(ram, out ramVal) && ramVal > 0, "Чтение объема RAM в ГБ (" + ram + " ГБ)");

        // Тест 4: Проверка URL-кодирования спецсимволов и пробелов
        string raw = "Intel(R) Core(TM) i5-11400F @ 2.60GHz";
        string encoded = Uri.EscapeDataString(raw);
        Assert(!encoded.Contains(" ") && encoded.Contains("%20"), "URL-кодирование параметров для передачи в Python");

        Console.WriteLine("\nИтог тестирования C#: Пройдено = " + passed + ", Ошибок = " + failed);
    }
}
