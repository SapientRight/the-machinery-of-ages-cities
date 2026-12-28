"""Starts a program on a desktop of its own, so that its windows never show up or take the focus while somebody uses the computer.

import hidden; game = hidden.Popen([java, '@args'], cwd=folder, out=folder / 'out.txt'); game.wait(600); game.kill()
python -B tmoa-tests/hidden.py            tries it with a small program
python -B tmoa-tests/hidden.py wait NAME  returns when no program of this name runs any more
"""
import ctypes
import msvcrt
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes as w
from pathlib import Path

k, u = ctypes.WinDLL('kernel32', use_last_error=True), ctypes.WinDLL('user32', use_last_error=True)
BELOW_NORMAL, NORMAL, NO_WINDOW, HANDLES, ALL = 0x4000, 0x20, 0x08000000, 0x100, 0x10000000
# BELOW_NORMAL while somebody plays or works at the computer, NORMAL is faster when nobody does.
PRIORITY = NORMAL


class Startup(ctypes.Structure):
    _fields_ = [('cb', w.DWORD), ('r1', w.LPWSTR), ('desktop', w.LPWSTR), ('title', w.LPWSTR)] + [
        (n, w.DWORD) for n in ('x', 'y', 'xs', 'ys', 'xc', 'yc', 'fill', 'flags')] + [
        ('show', w.WORD), ('r2', w.WORD), ('r3', ctypes.c_void_p), ('stdin', w.HANDLE), ('stdout', w.HANDLE), ('stderr', w.HANDLE)]


class Info(ctypes.Structure):
    _fields_ = [('process', w.HANDLE), ('thread', w.HANDLE), ('pid', w.DWORD), ('tid', w.DWORD)]


u.CreateDesktopW.restype = w.HANDLE
u.CreateDesktopW.argtypes = [w.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p, w.DWORD, w.DWORD, ctypes.c_void_p]
k.CreateProcessW.argtypes = [w.LPCWSTR, w.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, w.BOOL, w.DWORD, ctypes.c_void_p, w.LPCWSTR,
                             ctypes.c_void_p, ctypes.c_void_p]
k.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
k.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
k.TerminateProcess.argtypes = [w.HANDLE, w.UINT]


class Popen:
    def __init__(self, args, cwd, out):
        self.desktop = u.CreateDesktopW('tmoa_tests', None, None, 0, ALL, None)
        if not self.desktop:
            raise ctypes.WinError(ctypes.get_last_error())
        self.returncode, info = None, Info()
        with open(out, 'wb') as file:
            handle = msvcrt.get_osfhandle(file.fileno())
            k.SetHandleInformation(w.HANDLE(handle), 1, 1)
            start = Startup(desktop='winsta0\\tmoa_tests', flags=HANDLES, stdout=handle, stderr=handle)
            start.cb = ctypes.sizeof(start)
            line = ctypes.create_unicode_buffer(subprocess.list2cmdline([str(a) for a in args]))
            if not k.CreateProcessW(None, line, None, None, True, PRIORITY | NO_WINDOW, None, str(cwd), ctypes.byref(start), ctypes.byref(info)):
                raise ctypes.WinError(ctypes.get_last_error())
        self.handle, self.pid = info.process, info.pid

    def wait(self, seconds=None):
        if k.WaitForSingleObject(self.handle, 0xFFFFFFFF if seconds is None else int(seconds * 1000)):
            raise subprocess.TimeoutExpired('hidden program', seconds)
        code = w.DWORD()
        k.GetExitCodeProcess(self.handle, ctypes.byref(code))
        self.returncode = code.value
        return self.returncode

    def kill(self):
        k.TerminateProcess(self.handle, 1)


def running(name):
    out = subprocess.run(['tasklist', '/fi', f'imagename eq {name}', '/fo', 'csv', '/nh'], capture_output=True, text=True).stdout
    return name.lower() in out.lower()


if __name__ == '__main__':
    if sys.argv[1:2] == ['wait']:
        gone = 0
        while gone < 2:
            gone = 0 if running(sys.argv[2]) else gone + 1
            time.sleep(20)
        print(sys.argv[2], 'is closed')
    else:
        out = Path(tempfile.gettempdir()) / 'tmoa_hidden.txt'
        code = ("import ctypes,tkinter;u=ctypes.windll.user32;t=tkinter.Tk();t.update();b=ctypes.create_unicode_buffer(64);"
                "u.GetUserObjectInformationW(u.GetThreadDesktop(ctypes.windll.kernel32.GetCurrentThreadId()),2,b,128,None);print('window opened on',b.value)")
        p = Popen([sys.executable, '-c', code], cwd=tempfile.gettempdir(), out=out)
        print('exit', p.wait(30), out.read_text())
