# Tao bieu tuong "Giọng Đọc AI" ngoai Desktop (ghi de neu da co).
# Dung IShellLinkW (Unicode) de chay dung ca khi duong dan co dau tieng Viet.
$R = Split-Path -Parent $PSScriptRoot
$desk = [Environment]::GetFolderPath('Desktop')
$lnk = Join-Path $desk 'Giọng Đọc AI.lnk'
if (-not ('LoiTatTDH2' -as [type])) {
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
using System.Text;
[ComImport, Guid("00021401-0000-0000-C000-000000000046")] public class ShellLinkTDH {}
[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")]
public interface IShellLinkWTDH {
  void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder f, int c, IntPtr fd, uint fl);
  void GetIDList(out IntPtr p);
  void SetIDList(IntPtr p);
  void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder n, int c);
  void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string n);
  void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder d, int c);
  void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string d);
  void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder a, int c);
  void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string a);
  void GetHotkey(out short h);
  void SetHotkey(short h);
  void GetShowCmd(out int s);
  void SetShowCmd(int s);
  void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder p, int c, out int i);
  void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string p, int i);
  void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string p, uint r);
  void Resolve(IntPtr h, uint f);
  void SetPath([MarshalAs(UnmanagedType.LPWStr)] string f);
}
[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("0000010b-0000-0000-C000-000000000046")]
public interface IPersistFileTDH {
  void GetClassID(out Guid c);
  [PreserveSig] int IsDirty();
  void Load([MarshalAs(UnmanagedType.LPWStr)] string f, uint m);
  void Save([MarshalAs(UnmanagedType.LPWStr)] string f, [MarshalAs(UnmanagedType.Bool)] bool r);
  void SaveCompleted([MarshalAs(UnmanagedType.LPWStr)] string f);
  void GetCurFile([MarshalAs(UnmanagedType.LPWStr)] out string f);
}
public static class LoiTatTDH2 {
  public static void Tao(string lnk, string target, string args, string wd, string icon, string desc) {
    IShellLinkWTDH l = (IShellLinkWTDH)new ShellLinkTDH();
    l.SetPath(target);
    l.SetArguments(args);
    l.SetWorkingDirectory(wd);
    l.SetIconLocation(icon, 0);
    l.SetDescription(desc);
    l.SetShowCmd(1);
    ((IPersistFileTDH)l).Save(lnk, true);
  }
}
"@
}
$pyw = Join-Path $R 'tools\venv\Scripts\pythonw.exe'
$kd = '"' + (Join-Path $R 'scripts\khoi_dong.py') + '"'
[LoiTatTDH2]::Tao($lnk, $pyw, $kd, $R, (Join-Path $R 'scripts\giong_doc_ai.ico'), 'Mở Giọng Đọc AI (kênh Tech Dễ Hiểu)')
if (-not (Test-Path -LiteralPath $lnk)) { throw 'Không tạo được biểu tượng.' }
