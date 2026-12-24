using System;
using System.Diagnostics;

class Program {
    static string RunPs(string cmd) {
        var psi = new ProcessStartInfo("powershell", "-NoProfile -Command \"" + cmd + "\"") {
            RedirectStandardOutput = true, UseShellExecute = false, CreateNoWindow = true
        };
        var p = Process.Start(psi);
        string outStr = p.StandardOutput.ReadToEnd().Trim();
        p.WaitForExit();
        return string.IsNullOrEmpty(outStr) ? "Unknown" : outStr;
    }

    static void Main() {
        Console.WriteLine("=== Project GameSaw: Авто-анализ ПК ===");
        Console.WriteLine("Сканируем железо...");

        string cpu = RunPs("(Get-CimInstance Win32_Processor).Name");
        string gpu = RunPs("(Get-CimInstance Win32_VideoController | Select-Object -Last 1).Name");
        string ram = RunPs("[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)");

        Console.WriteLine("\nПроцессор: " + cpu);
        Console.WriteLine("Видеокарта: " + gpu);
        Console.WriteLine("ОЗУ: " + ram + " ГБ");
        Console.WriteLine("\nОткрываем сайт с играми...");

        string args = string.Format("server.py \"{0}\" \"{1}\" \"{2}\"",
            Uri.EscapeDataString(cpu), Uri.EscapeDataString(gpu), ram);

        Process.Start("python", args).WaitForExit();
    }
}
