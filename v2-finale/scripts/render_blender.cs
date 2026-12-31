using System;
using System.ComponentModel;
using System.Diagnostics;
using System.Runtime.InteropServices;

public static class RenderJob {
    [StructLayout(LayoutKind.Sequential)]
    struct Limits {
        public long ProcessTime, JobTime;
        public uint Flags;
        public UIntPtr MinWorkingSet, MaxWorkingSet;
        public uint ActiveProcessLimit;
        public UIntPtr Affinity;
        public uint PriorityClass, SchedulingClass;
    }
    [StructLayout(LayoutKind.Sequential)]
    struct ExtendedLimits {
        public Limits Basic;
        public ulong ReadOps, WriteOps, OtherOps, ReadBytes, WriteBytes, OtherBytes;
        public UIntPtr ProcessMemory, JobMemory, PeakProcessMemory, PeakJobMemory;
    }
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern IntPtr CreateJobObject(IntPtr attributes, string name);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool SetInformationJobObject(IntPtr job, int type, ref ExtendedLimits info, int size);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);

    // Join before starting Blender. The child inherits job membership at
    // creation, but only this guard holds the kill-on-close handle.
    static void Enter() {
        const int JobObjectExtendedLimitInformation = 9;
        const uint KillOnJobClose = 0x2000;
        var limits = new ExtendedLimits();
        limits.Basic.Flags = KillOnJobClose;
        // Deliberately keep this non-inheritable handle open until process exit.
        var job = CreateJobObject(IntPtr.Zero, null);
        if (job == IntPtr.Zero ||
            !SetInformationJobObject(job, JobObjectExtendedLimitInformation, ref limits, Marshal.SizeOf(limits)) ||
            !AssignProcessToJobObject(job, new IntPtr(-1))) {
            throw new Win32Exception();
        }
    }

    static int Main(string[] args) {
        try {
            int seconds = int.Parse(args[1]);
            var start = new ProcessStartInfo(args[0], args[2]) { UseShellExecute = false };
            Enter();
            using (var child = Process.Start(start)) {
                if (child.WaitForExit(checked(seconds * 1000))) return child.ExitCode;

                Console.Error.WriteLine("Render timed out after {0}s (Windows PID {1})", seconds, child.Id);
                // Headless processes have no window for a graceful WM_CLOSE.
                // Keep the handle open, even if the child exits during cleanup.
                try {
                    if (!child.CloseMainWindow() || !child.WaitForExit(10000)) child.Kill();
                } catch (InvalidOperationException) {
                    if (!child.HasExited) throw;
                }
                child.WaitForExit();
                return 124;
            }
        } catch (Exception error) {
            Console.Error.WriteLine("Render guard: " + error.Message);
            return 125;
        }
    }
}
