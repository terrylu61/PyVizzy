"""Text for the binding window, in English and Chinese.

The window is the only part of PyVizzy with prose, so the translation lives
here instead of the compiler. ``resolve`` picks a language from an explicit
request or, for ``auto``, from the Windows UI language.
"""

from __future__ import annotations

import locale
import sys

LANGUAGES = ("en", "zh")

TEXTS = {
    "en": {
        "window_title": "PyVizzy · Host bindings",
        "heading": "Program host bindings",
        "label_craft": "Craft",
        "label_source": "Python file",
        "label_host": "Target host",
        "browse": "Browse…",
        "save": "Save binding",
        "save_build": "Save and write to craft",
        "stop": "Stop telemetry",
        "status_pick": "Select a source file and target host",
        "status_no_hosts": "This craft has no program host",
        "status_bound": "Bound {name} → host {pid}",
        "status_written": "Wrote {name} to {craft} · host {pid}",
        "recorder_stopped": "Recorder stopped",
        "recorder_waiting": "Waiting for game telemetry: ",
        "recorder_active": "Recording: ",
        "recorder_done": "Recording finished: ",
        "recorder_failed": "Recorder exited with an error: ",
        "error_pick": "Select a Python file and a host",
        "error_host_changed": "The host changed; reselect the craft",
        "error_config_changed": "The configuration changed externally; reopen the window",
        "error_title": "Operation failed",
        "switch_title": "Switch craft",
        "switch_text": "Switching clears the previous craft's bindings. Continue?",
        "replace_title": "Replace binding",
        "replace_text": "Host {pid} is bound to {key}. Rebind it to {name}?",
        "filetype_craft": "Craft XML",
        "filetype_python": "Python",
    },
    "zh": {
        "window_title": "PyVizzy · 主机绑定",
        "heading": "程序主机绑定",
        "label_craft": "Craft",
        "label_source": "Python 文件",
        "label_host": "目标主机",
        "browse": "浏览…",
        "save": "保存绑定",
        "save_build": "保存并写入 craft",
        "stop": "停止遥测",
        "status_pick": "请选择源文件和目标主机",
        "status_no_hosts": "这个 craft 没有程序主机",
        "status_bound": "已绑定 {name} → 主机 {pid}",
        "status_written": "已将 {name} 写入 {craft} · 主机 {pid}",
        "recorder_stopped": "记录器已停止",
        "recorder_waiting": "等待游戏遥测：",
        "recorder_active": "正在记录：",
        "recorder_done": "记录结束：",
        "recorder_failed": "记录器异常退出：",
        "error_pick": "请选择 Python 文件和主机",
        "error_host_changed": "主机已变更，请重新选择 craft",
        "error_config_changed": "配置已在外部更改，请重新打开窗口",
        "error_title": "操作失败",
        "switch_title": "切换 craft",
        "switch_text": "切换后将清空旧 craft 的绑定，继续吗？",
        "replace_title": "替换绑定",
        "replace_text": "主机 {pid} 当前绑定 {key}，改绑到 {name} 吗？",
        "filetype_craft": "Craft XML",
        "filetype_python": "Python",
    },
}


def _system_is_chinese() -> bool:
    if sys.platform == "win32":
        try:
            import ctypes

            # A LANGID whose primary language is 0x04 is Chinese.
            return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x04
        except (AttributeError, OSError, ValueError):
            pass
    tag = locale.getdefaultlocale()[0] or ""
    return tag.lower().startswith("zh")


def resolve(language: str = "auto") -> str:
    """Return the language to use: an explicit ``en``/``zh``, else the system's."""
    if language in LANGUAGES:
        return language
    return "zh" if _system_is_chinese() else "en"


def strings(language: str = "auto") -> dict[str, str]:
    return TEXTS[resolve(language)]
