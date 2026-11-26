"""桌面小猫启动入口：python main.py（或 pythonw main.py 无控制台运行）。"""

import ctypes

from pixel_cat.app import PetApp

MUTEX_NAME = "Local\\PixelCatPet_SingleInstance"
ERROR_ALREADY_EXISTS = 183

# 进程存活期间必须一直持有这个句柄，互斥量才有效
_mutex_handle = None


def _acquire_single_instance():
    """用本地互斥量保证只有一只小猫在运行（开机自启 + 手动点快捷方式不会重复）。"""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        return None
    return handle


def main():
    global _mutex_handle
    _mutex_handle = _acquire_single_instance()
    if _mutex_handle is None:
        return
    PetApp().run()


if __name__ == "__main__":
    main()
