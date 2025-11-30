import time
import tkinter as tk

class TimeRangeHelper:
    @staticmethod
    def validate_time_format(time_str):
        try:
            time.strptime(time_str, "%H:%M")
            return True
        except Exception:
            return False

    @staticmethod
    def is_now_in_range(start, end, now=None):
        if now is None:
            now = time.strftime("%H:%M")
        if start <= end:
            return start <= now < end
        else:
            # 跨午夜
            return now >= start or now < end

class TimeAndRestManager:
    """
    封装特定时间自动生效和倒计时强制休息功能，提供接口供主程序调用。
    """
    def __init__(self, root, log_func, start_proxy_func, stop_proxy_func, get_proxy_status=None):
        self.root = root
        self.log_message = log_func
        self.start_proxy_action = start_proxy_func
        self.stop_proxy_action = stop_proxy_func
        self.get_proxy_status = get_proxy_status  # 新增：外部传入的代理状态获取函数
        self.Time_Set = None
        self.Countdown = None
        self.label_countdown = None

    def set_time_range(self, start, end):
        if TimeRangeHelper.validate_time_format(start) and TimeRangeHelper.validate_time_format(end):
            self.Time_Set = (start, end)
            self.log_message(f"已设置屏蔽生效时间段: {start} - {end}")
        else:
            self.log_message("时间格式错误，请输入 HH:MM")

    def reset_time_range(self):
        self.Time_Set = None
        self.log_message("已取消屏蔽生效时间段")

    def set_countdown(self, mins):
        try:
            mins = int(mins)
            if mins <= 0:
                raise ValueError
            self.Countdown = mins * 60
            self.log_message(f"倒计时已启动: {mins} 分钟")
        except Exception:
            self.log_message("倒计时输入有误，请输入正整数分钟数")

    def reset_countdown(self):
        self.Countdown = None
        if self.label_countdown:
            self.label_countdown.config(text="剩余: --:--")
        self.log_message("已取消倒计时")

    def poll(self):
        # 1. 检查特定时间自动生效
        proxy_on = self.get_proxy_status() if self.get_proxy_status else False
        if self.Time_Set:
            start, end = self.Time_Set
            if TimeRangeHelper.is_now_in_range(start, end):
                if not proxy_on:
                    self.log_message("生效时间到，自动启动屏蔽功能")
                    self.start_proxy_action()
            else:
                if proxy_on:
                    self.log_message("生效时间结束，自动关闭屏蔽功能")
                    self.stop_proxy_action()
        # 2. 检查倒计时
        if self.Countdown is not None:
            if self.Countdown > 0:
                mins, secs = divmod(self.Countdown, 60)
                if self.label_countdown:
                    self.label_countdown.config(text=f"剩余: {mins:02d}:{secs:02d}")
                self.Countdown -= 1
            else:
                if self.label_countdown:
                    self.label_countdown.config(text="剩余: 00:00")
                self.Countdown = None
                self.log_message("倒计时结束，强制休息1分钟！")
                self.force_rest()
        self.root.after(1000, self.poll)

    def force_rest(self):
        rest_win = tk.Toplevel(self.root)
        rest_win.title("强制休息")
        rest_win.attributes("-fullscreen", True)
        rest_win.grab_set()
        tk.Label(rest_win, text="请休息1分钟！", font=("Arial", 32)).pack(expand=True)
        rest_win.protocol("WM_DELETE_WINDOW", lambda: None)
        def close_rest():
            rest_win.grab_release()
            rest_win.destroy()
        rest_win.after(60 * 1000, close_rest)
