import queue
import tkinter as tk
from tkinter import scrolledtext
import sys
import os

# 消除windows开启子进程使用spawn而非fork模式的影响
from multiprocessing import freeze_support

# Add parent directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import my_rules_engine
import my_proxy_engine
from time_set import TimeAndRestManager

rules_engine = my_rules_engine.RulesEngine()

proxy_engine = my_proxy_engine.ProxyEngine()

# time_rest_manager 在类里面创建

class ProxyApp:

    def initialize_attributes(self):
        """
        initialize frames and some layout attributes
        """
        self.options_frame = None
        #########
        self.option_button_padding = None
        self.option_button_size = None
        #########
        self.cur_option_in_option_frame = None
        self.proxy_option_button = None
        self.rules_option_button = None
        self.log_option_button = None

        self.widge_frame = None
        self.cur_frame_in_widge_frame = None 
        
        self.proxy_frame = None
        self.mannual_start_proxy_frame = None
        self.auto_start_proxy_frame = None
        # 特定时间自动生效功能需要的属性
        self.proxy_turn_on = False

        self.rules_frame = None
        self.add_rules_frame = None

        self.log_frame = None
        self.log_message_queues = []
        self.log_message_queues.append(proxy_engine.log_message_queue)
        self.log_message_queues.append(rules_engine.log_message_queue)

    def initialize_layout(self, root):
        """
        #   parameter: root: Tk
        #   process: invoke create_options_frame
        #            invoke create_widge_frame
        #            show_proxy_frame()
        """
        self.create_options_frame(root)

        self.create_widge_frame(root)

        self.create_initial_interface()
        
    def create_initial_interface(self):
        self.proxy_frame.pack_forget()
        self.rules_frame.pack_forget()
        self.log_frame.pack_forget()

        # 在这里设置初始页面
        self.show_proxy_frame()
        

    def create_options_frame(self, root):
        """
        #   parameter: root: Tk
        #   process: create options_frame
        #            invoke create_options_frame_content
        """

        self.options_frame = tk.Frame(root, width=25, bg="pink")
        self.options_frame.pack(side="left", fill="y")

        self.create_options_frame_content(self.options_frame)

    def create_options_frame_content(self, options_frame):
        """
        #   parameter: options_frame: Frame
        #   process: invoke create_proxy_option_button
        #            invoke create_rules_option_button
        #            invoke create_log_option_button
        #
        """

        # TODO
        self.create_proxy_option_button(options_frame)
        self.create_rules_option_button(options_frame)
        self.create_log_option_button(options_frame)


    def create_widge_frame(self, root):
        """
        #   parameter: root: tk.Tk
        #   process: create widge_frame
        #            invoke create_proxy_frame
        #            invoke create_rules_frame
        #            invoke create_log_frame
        """

        self.widge_frame = tk.Frame(root)
        self.widge_frame.pack(fill="both")

        # TODO
        self.create_proxy_frame(self.widge_frame)
        
        self.create_rules_frame(self.widge_frame)
        
        self.create_log_frame(self.widge_frame)
        

    def create_log_frame(self, widge_frame):
        """
        #   parameter: widge_frame: Frame
        #   process: create log_frame
        #            invoke create_log_frame_content
        """

        self.log_frame = tk.Frame(widge_frame)
        self.log_frame.pack(fill='both')

        self.create_log_frame_content(self.log_frame)

    def create_log_frame_content(self, log_frame):
        """
        #   parameter: log_frame: Frame
        #   process: create prompt label
        #            create a ScrolledText to show logs (remember to set self.log_area)
        #            create a 'clear logs' button
        #            ensure the def of 'clear_logs' method
        """

        tk.Label(log_frame, text="日志").pack()
        self.log_text = scrolledtext.ScrolledText(log_frame, state=tk.DISABLED)
        self.log_text.pack()

        self.clear_log_button = tk.Button(log_frame, text="清空日志", command=self.clear_logs)
        self.clear_log_button.pack()

        # 开启add_log_in_queues功能
        self.root.after(1000, self.add_log_message_in_queues)


    def add_log_message_in_queues(self):

        for log_message_queue in self.log_message_queues:
            # print("这里是for log_message_queue in self.log_message_queues内部逻辑")
            self.add_log_message_in_queue(log_message_queue)
        self.root.after(1000, self.add_log_message_in_queues)    


    def add_log_message_in_queue(self, log_message_queue):
        """
        #   parameter: none
        #   process: creat a loop
        #            invoke get() method (try...except empty)
        #            insert it into self.log_text
        #            break when empty
        """

        while True:
            try:
                # print("这里是add_log_message_in_queue内部逻辑")
                log_message = log_message_queue.get_nowait()
                self.add_log_message(log_message)
            except queue.Empty:
                break


    # TODO:
    def add_log_message(self, log_message):
        """
        #   parameter: log_area: ScrolledText
        #   process: add log_message into log_text
        """

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"\n{log_message}")
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)


    def clear_logs(self):
        """
        #   parameter: none
        #   process: invoke delete method in tkinter
        """
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.config(state=tk.DISABLED)




    def create_proxy_frame(self, widge_frame):
        """
        #   parameter: widge_frame: Frame
        #   process: create proxy_frame
        #            invoke create_proxy_frame_content
        #            hide proxy_frame
        """

        self.proxy_frame = tk.Frame(widge_frame)
        self.proxy_frame.pack(fill="both")

        self.create_proxy_frame_content(self.proxy_frame)
        

        
    def create_rules_frame(self, widge_frame):
        """"
        #   parameter: widge_frame: Frame
        #   process: create rules_frame
        #            invoke create_rules_frame_content
        #            hide rules_frame
        """

        self.rules_frame = tk.Frame(widge_frame)
        self.rules_frame.pack(fill="both")

        # TODO:
        self.create_rules_frame_content(self.rules_frame)



    def create_proxy_frame_content(self, proxy_frame: tk.Frame):
        """
        #   parameter: proxy_frame: Frame
        #   process: invoke create_mannual_start_proxy_frame (it will invoke create_content method then)
        #            invoke create_auto_start_proxy_frame
        """

        self.mannual_start_proxy_frame = tk.Frame(proxy_frame, height=80)
        self.mannual_start_proxy_frame.pack(fill="x")
        self.create_mannual_start_proxy_frame_content(self.mannual_start_proxy_frame)

        self.auto_start_proxy_frame = tk.Frame(proxy_frame, height=80)
        self.auto_start_proxy_frame.pack(fill="x")
        self.create_auto_start_proxy_frame_content(self.auto_start_proxy_frame)

        self.countdown_force_rest_frame = tk.Frame(proxy_frame, height=80)
        self.countdown_force_rest_frame.pack(fill="x")
        self.create_countdown_force_rest_frame_content(self.countdown_force_rest_frame)

        # TODO:
        # 这里以后修改一下封装方式，太丑了这样
        #
        # time_rest_manager 的创建
        self.time_rest_manager = TimeAndRestManager(
            self.auto_start_proxy_frame,
            self.add_log_message,
            self._auto_start_proxy,
            self._auto_stop_proxy,
            get_proxy_status=lambda: self.proxy_turn_on
        )
        self.time_rest_manager.label_countdown = self.label_countdown
        self.time_rest_manager.poll()



    def create_mannual_start_proxy_frame_content(self, mannual_start_proxy_frame):
        """
        #   parameter: mannual_start_proxy_frame: Frame
        #   process: create proxy_mode Radiobutton
        #            create proxy_start button
        #            create proxy_stop button
        """

        tk.Label(mannual_start_proxy_frame, text="手动屏蔽功能").pack()

        self.proxy_mode_var = tk.StringVar(mannual_start_proxy_frame, value="1")
        self.proxy_mode1_button = tk.Radiobutton(mannual_start_proxy_frame, text="屏蔽网址模式", 
                                                 variable=self.proxy_mode_var, value="1")
        self.proxy_mode1_button.pack()
        self.proxy_mode2_button = tk.Radiobutton(mannual_start_proxy_frame, text="屏蔽元素模式", 
                                                 variable=self.proxy_mode_var, value="2")
        self.proxy_mode2_button.pack()

        self.proxy_start_button = tk.Button(mannual_start_proxy_frame, text="开启屏蔽", 
                                            command=self.start_proxy_action)
        self.proxy_start_button.pack()
        self.proxy_stop_button = tk.Button(mannual_start_proxy_frame, text="关闭屏蔽", 
                                           state=tk.DISABLED, command=self.stop_proxy_action)
        self.proxy_stop_button.pack()

    

    def start_proxy_action(self):
        """
        #   parameter: none
        #   process: disenable start button and enable stop button
        #            disenable proxy_mode_button1&2
        #            start proxy_process (封装好的)
        """

        self.proxy_start_button.config(state=tk.DISABLED)
        self.proxy_stop_button.config(state=tk.NORMAL)

        self.proxy_mode1_button.config(state=tk.DISABLED)
        self.proxy_mode2_button.config(state=tk.DISABLED)

        proxy_engine.start_proxy_process(self.proxy_mode_var.get())
        
        self.proxy_turn_on = True


    def stop_proxy_action(self): 
        """
        #   parameter: none
        #   process: enable start button and disenable stop button
        #            enable proxy_mode_button1&2
        #            stop proxy_process (封装好的)
        """
        
        self.proxy_start_button.config(state=tk.NORMAL)
        self.proxy_stop_button.config(state=tk.DISABLED)

        self.proxy_mode1_button.config(state=tk.NORMAL)
        self.proxy_mode2_button.config(state=tk.NORMAL)

        proxy_engine.stop_proxy_process()

        self.proxy_turn_on = False


    def create_auto_start_proxy_frame_content(self, auto_start_proxy_frame: tk.Frame):
        """
        #   parameter: auto_start_proxy_frame: Frame
        #   process: do nothing right now
        """

        # 特定时间自动生效功能区
        
        frame_time = tk.LabelFrame(auto_start_proxy_frame, text="屏蔽功能生效时间设置", padx=5, pady=5)
        frame_time.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_time, text="开始时间 (HH:MM):").pack(side="left")
        self.entry_time_start = tk.Entry(frame_time, width=8)
        
        self.entry_time_start.pack(side="left")
        tk.Label(frame_time, text="结束时间 (HH:MM):").pack(side="left")
        
        self.entry_time_end = tk.Entry(frame_time, width=8)
        self.entry_time_end.pack(side="left")
        
        self.btn_set_time = tk.Button(frame_time, text="设置生效时间", command=self._set_time_range)
        self.btn_set_time.pack(side="left", padx=2)
        
        self.btn_reset_time = tk.Button(frame_time, text="取消生效时间", command=self._reset_time_range)
        self.btn_reset_time.pack(side="left", padx=2)

    def _set_time_range(self):
        start = self.entry_time_start.get().strip()
        end = self.entry_time_end.get().strip()
        self.time_rest_manager.set_time_range(start, end)

    def _reset_time_range(self):
        self.time_rest_manager.reset_time_range()

    def _set_countdown(self):
        val = self.entry_countdown.get().strip()
        self.time_rest_manager.set_countdown(val)

    def _reset_countdown(self):
        self.time_rest_manager.reset_countdown()

    def _auto_start_proxy(self):
        if not self.proxy_turn_on:
            self.start_proxy_action()

    def _auto_stop_proxy(self):
        if self.proxy_turn_on:
            self.stop_proxy_action()


    def create_countdown_force_rest_frame_content(self, countdown_force_rest_frame):
    #   parameter: countdown_force_rest_frame: Frame
    #   process: 
        frame_countdown = tk.LabelFrame(countdown_force_rest_frame, text="倒计时时间设置", padx=5, pady=5)
        frame_countdown.pack(fill="x", padx=10, pady=5)
        
        tk.Label(frame_countdown, text="倒计时(分钟):").pack(side="left")
        
        self.entry_countdown = tk.Entry(frame_countdown, width=8)
        self.entry_countdown.pack(side="left")
        
        self.btn_set_countdown = tk.Button(frame_countdown, text="启动倒计时", command=self._set_countdown)
        self.btn_set_countdown.pack(side="left", padx=2)
        
        self.btn_reset_countdown = tk.Button(frame_countdown, text="取消倒计时", command=self._reset_countdown)
        self.btn_reset_countdown.pack(side="left", padx=2)
        
        self.label_countdown = tk.Label(frame_countdown, text="剩余: --:--")
        self.label_countdown.pack(side="left", padx=10)



    def create_rules_frame_content(self, rules_frame):
        """
        #   parameter: rules_frame: Frame
        #   process: invoke create_add_rules_frame (it will invoke create_content method then)
        #            invoke create_remove_rules_frame
        """
        self.add_rules_frame = tk.Frame(rules_frame)
        self.add_rules_frame.pack()

        self.create_add_rules_content(self.add_rules_frame)

        # TODO
        self.remove_rules_frame = tk.Frame(rules_frame)
        self.remove_rules_frame.pack()
        self.create_remove_rules_content(self.remove_rules_frame)

    def create_add_rules_content(self, add_rules_frame):
        """
        #   parameter: rules_frame: Frame
        #   process: create prompt_label
        #            create add_mode_button
        #            create input_text
        #            create add_button
        """
        
        tk.Label(add_rules_frame, text="添加规则功能").pack()
    
        self.add_rules_mode_var = tk.StringVar(add_rules_frame, value="2")
        self.add_website_rules_mode_button = tk.Radiobutton(add_rules_frame, text="添加网址屏蔽规则", 
                                                            variable=self.add_rules_mode_var, value="1")
        self.add_website_rules_mode_button.pack()
        
        self.add_element_rules_mode_button = tk.Radiobutton(add_rules_frame, text="添加元素屏蔽规则",
                                                            variable=self.add_rules_mode_var, value="2")
        self.add_element_rules_mode_button.pack()


        tk.Label(add_rules_frame, text="URL:").pack()
        self.url_entry = tk.Entry(add_rules_frame)
        self.url_entry.pack()

        tk.Label(add_rules_frame, text="CSS:").pack()
        self.css_entry = tk.Entry(add_rules_frame)
        self.css_entry.pack()
        # self.css_entry.config(state=tk.DISABLED)


        def unable_to_write_entry(*args):
            self.add_log_message("当前添加规则模式变量为：", self.add_rules_mode_var.get())
            if self.add_rules_mode_var.get() == "1":
                # print("进入if语句")
                self.css_entry.delete(0, tk.END)
                self.css_entry.config(state=tk.DISABLED)
            if self.add_rules_mode_var.get() == "2":
                self.css_entry.config(state=tk.NORMAL)

        self.add_rules_mode_var.trace_add("write", unable_to_write_entry)


        self.add_rules_button = tk.Button(add_rules_frame, command=self.add_rules_action, text="添加规则")
        self.add_rules_button.pack()


    def add_rules_action(self):
        """
        #   parameter: none
        #   process: read self.add_rules_mode_var ("1" for website, "2" for element)
        #            invoke the add_rules_funciton in rules_engine
        #            invoke refresh_proxy
        """
        if self.add_rules_mode_var.get() == "1":
            url = self.url_entry.get()
            rules_engine.add_website_rules(url)
            # print("您已添加屏蔽网址规则，新的规则列表如下：")
            # print(rules_engine.get_all_rules())
        if self.add_rules_mode_var.get() == "2":
            url = self.url_entry.get()
            css = self.css_entry.get()
            rules_engine.add_elements_rules(url, css)
            # print("您已添加屏蔽元素规则，新的规则列表如下：")
            # print(rules_engine.get_all_rules())
        
        # TODO:
        # 刷新self.show_rules:listbox
        self.refresh_show_rules_listbox()

        # TODO:
        # refresh_proxy
        proxy_engine.refresh_proxy_process()


    def create_remove_rules_content(self, remove_rules_frame):
        """
        #   parameter: remove_rules_frame: Frame
        #   process: create prompt_label
        #            create show_rules_scrolled_text
        #            create remove_button
        #            refresh_proxy
        """

        tk.Label(remove_rules_frame, text="删除规则功能").pack()

        self.show_rules_listbox = tk.Listbox(remove_rules_frame, selectmode=tk.MULTIPLE)
        # refresh show rules
        self.refresh_show_rules_listbox()


        def get_all_selected_rules() -> list:
            # get curselection
            # use get(i) method

            all_selected_rules = []
            for i in self.show_rules_listbox.curselection():
                all_selected_rules.append(self.show_rules_listbox.get(i))
            return all_selected_rules
        
        def remove_single_rule(rule):
            """
            #   parameter: rule: str | tuple with two str
            #   process: check the data type of rule
            #            invoke remove_website_rules or remove_elements_rules in rules_engine
            """
            if isinstance(rule, str):
                rules_engine.remove_website_rules(rule)
            if isinstance(rule, tuple):
                rules_engine.remove_elements_rules(rule)

        def remove_all_selected_rule(all_selected_rules: list):
            for rule in all_selected_rules:
                remove_single_rule(rule)


        def remove_all_selected_rule_action():
            all_selected_rules = get_all_selected_rules()
            remove_all_selected_rule(all_selected_rules)
            
            # TODO:
            # 刷新listbox
            self.refresh_show_rules_listbox()

            # TODO:
            # 刷新proxy_process
            proxy_engine.refresh_proxy_process()


        self.remove_rules_button = tk.Button(remove_rules_frame, text="删除所选规则", command=remove_all_selected_rule_action)
        self.remove_rules_button.pack()
        

    def refresh_show_rules_listbox(self):
        self.show_rules_listbox.delete(0, tk.END)
        rules_dict = rules_engine.get_all_rules()
        for rule_type in rules_dict:
            for rule in rules_dict[rule_type]:
                self.show_rules_listbox.insert(tk.END, rule)
        self.show_rules_listbox.pack()


    def create_proxy_option_button(self, options_frame):
        """
        #   parameter: options_frame: Frame
        #   process: create a button with self.option_button_padding and self.option_button_size
        #            binding the button with 'show_proxy_frame' method
        #            (when invoke 'show_proxy_frame', remember to disable the proxy_option_button)
        """

        self.proxy_option_button = tk.Button(options_frame, text="代理", command=self.show_proxy_frame)
        self.proxy_option_button.pack()

    def create_rules_option_button(self, options_frame):

        self.rules_option_button = tk.Button(options_frame, text="规则", command=self.show_rules_frame)
        self.rules_option_button.pack()

    def create_log_option_button(self, options_frame):

        self.log_option_button = tk.Button(options_frame, text="日志", command=self.show_log_frame)
        self.log_option_button.pack()
    

    def show_proxy_frame(self):
        """
        #   parameter: none (because we need to bind it with button)
        #   process: enable the self.cur_option_in_option_frame and reset self.cur_option_in_option_frame
        #            disenable the self.proxy_option_button
        #            hide self.cur_frame_in_widge_frame(if not None) and set self.cur_widge_frame = self.proxy_frame
        #            self.proxy_frame.pack()
        """
        if self.cur_option_in_option_frame:
            self.cur_option_in_option_frame.config(state=tk.NORMAL)
        self.cur_option_in_option_frame = self.proxy_option_button
        self.proxy_option_button.config(state=tk.DISABLED)
        
        if self.cur_frame_in_widge_frame:
            self.cur_frame_in_widge_frame.pack_forget()
        self.cur_frame_in_widge_frame = self.proxy_frame
        if self.proxy_frame:
            self.proxy_frame.pack()

    def show_rules_frame(self):
        
        if self.cur_option_in_option_frame:
            self.cur_option_in_option_frame.config(state=tk.NORMAL)
        self.cur_option_in_option_frame = self.rules_option_button
        self.rules_option_button.config(state=tk.DISABLED)

        if self.cur_frame_in_widge_frame:
            self.cur_frame_in_widge_frame.pack_forget()
        self.cur_frame_in_widge_frame = self.rules_frame
        if self.rules_frame:
            self.rules_frame.pack()


    def show_log_frame(self):
    
        if self.cur_option_in_option_frame:
            self.cur_option_in_option_frame.config(state=tk.NORMAL)
        self.cur_option_in_option_frame = self.log_option_button
        self.log_option_button.config(state=tk.DISABLED)

        if self.cur_frame_in_widge_frame:
            self.cur_frame_in_widge_frame.pack_forget()
        self.cur_frame_in_widge_frame = self.log_frame
        if self.log_frame:
            self.log_frame.pack()
    
    # # 用于Debug
    # def print_log_message_queues(self):
    #     for log_message_queue in self.log_message_queues:
    #         while True:
    #             try:
    #                 log_message = log_message_queue.get_nowait()
    #                 print(log_message)
    #             except queue.Empty:
    #                 break


    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("我的超级屏蔽器 MVP")
        self.root.geometry("600x450")



        self.initialize_attributes()
        self.initialize_layout(root)
        


if __name__ == "__main__":
    sys.stdout = open('output.txt', 'w')  # 仅在打包时添加手动重定向
    sys.stderr = open('error.txt', 'w')  # 仅在打包时添加手动重定向

    freeze_support()
    

    # 创建主窗口
    root = tk.Tk()
    # 实例化 APP
    app = ProxyApp(root)
    
    # 退出时自动关闭代理
    import atexit
    atexit.register(proxy_engine.stop_proxy_process)

    # 进入 GUI 主循环 (前台服务员开始上班)
    try:
        root.mainloop()
    finally:
        sys.stdout.close()  # 仅在打包时添加关闭文件流
        sys.stderr.close() # 仅在打包时添加关闭文件流    