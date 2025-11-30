import asyncio
from mitmproxy import options
from mitmproxy.tools.dump import DumpMaster
from multiprocessing import Process, Queue
from proxy_addon import MyBlocker
from winproxy import ProxySetting
import time

# TODO:把需要的其他类示例放在ProxyEngine里示例，确保清晰的生命周期
# TODO:start_proxy_process在开始时，强制调用self.stop_proxy_process()确保每次启动前资源已经释放
# TODO:start_proxy_server在proxy_process.start()之后再调用
# TODO:把代理地址从__init__提取出来，通过加载自配置文件来设置
# TODO:创建constants.py文件，定义MODE_URL_BLOCK = "1",MODE_ELEMENT_BLOCK = "2"
# TODO:不应该在__init__中创建Process，应该在start_proxy_process()中创建并启动，放置Windows中由于spawn导致的崩溃
# TODO:stop_proxy_process()不够安全
# TODO:子进程异常不会写报错日志
# TODO:日志系统架构升级成logging
# TODO:屏蔽模式1,2绑定在addon中，扩展性不够好，未来改成读取配置文件


proxy_setting = ProxySetting()

class ProxyEngine():
    
    # data:
    #   host: str; port: int
    #   proxy_process
    #   mode: str ("1" and "2")

    def __init__(self):
        # initialize process
        # initialize host, port
        self.host = '127.0.0.1'
        self.port = 8080
        self.server = self.host + ":" + str(self.port)

        self.log_message_queue = Queue()

        self.mode = "1"
        self.cur_proxy_mode = "1"

        self.proxy_process = None
        self.create_proxy_process(self.cur_proxy_mode)
        pass



    def create_proxy_process(self, mode):
        """
        #   parameter: mode: str
        #   process: create a process binding with function_run_proxy
        #
        """

        self.proxy_process = Process(target=run_proxy_in_subprocess, args=(self.log_message_queue, mode, self.host, self.port))


    def start_proxy_process(self, mode):
        """
        #   parameter: mode: str("1" and "2")
        #   process: if mode != self.cur_proxy_mode: recreate a new Process with mode
        #            run proxy_process if process != None
        #            start proxy_server and set its host and port
        """

        # 每次调用start，都要重新创建Process
        self.cur_proxy_mode = mode
        self.create_proxy_process(self.cur_proxy_mode)
        
        if self.proxy_process != None:
            # TODO:
            self.start_proxy_server()

            # print("这里是开启process的代码逻辑")
            self.proxy_process.start()
            self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + ": 正在启动代理")




    def stop_proxy_process(self):
        """
        #   parameter: none
        #   process: stop the proxy_process if != None
        #            stop proxy_server
        """

        if self.proxy_process != None:        
            self.stop_proxy_server()
            self.proxy_process.terminate()
            self.proxy_process.join()
            self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + ": 已停止代理")


    def refresh_proxy_process(self):
        """
        #   when rules change, refresh proxy process
        #   Q: if change, do I need to refresh? -- A: yes
        #   parameter: none
        #   process: stop process
        #            then re-start process
        """


        if self.proxy_process != None:
            self.stop_proxy_process()
            self.start_proxy_process(self.cur_proxy_mode)
            
            self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + ": 正在刷新代理...")
    
    
    def start_proxy_server(self):
        """
        #   parameter: none
        """

        proxy_setting.enable = True
        proxy_setting.server = self.server
        proxy_setting.registry_write()
        
        # print("1当前时:xxx, 已开启代理服务器: ")
        # print(f"Socket: {self.server}")        
        
    def stop_proxy_server(self):
        """
        #   parameter: none
        """
        proxy_setting.enable = False
        proxy_setting.registry_write()

        # print("5当前时:xxx, 已关闭代理服务器 ")


    def add_log_message(self, message: str):
        self.log_message_queue.put(message)


def run_proxy_in_subprocess(log_message_queue, mode, listen_host, listen_port):
    """
    #   parameter: listen_host: str; listen_port: int
    #   process: invoke run_proxy_helper
    #            create loop, set the loop
    #            add run_proxy_helper event into the loop
    #            close loop
    """

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # print("3当前时间：xxx")
    # print("3(此部分以后替换成log,位于PorxyEngine)")
    # print("3正在启动代理")

    loop.run_until_complete(run_proxy_in_subprocess_helper(log_message_queue, mode, listen_host, listen_port))
    loop.stop()
    # print("6当前时间：xxx")
    # print("6已关闭代理")
    loop.close()


async def run_proxy_in_subprocess_helper(log_message_queue: Queue, mode, listen_host, listen_port):
        """
        #   parameter: listen_host: str; listen_port: int
        #   process:  create options and use options to create master
        #             add MyBlocker addon into master
        #             call await master.run()
        """
        opts = options.Options(listen_host=listen_host, listen_port=listen_port)
        master = DumpMaster(opts)

        my_addon = MyBlocker()
        my_addon.blocker_mode = mode

        master.addons.add(my_addon)


        try:
            log_message_queue.put(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + ": 启动代理成功")
            await master.run()
        except KeyboardInterrupt:
            master.shutdown()

        pass





# Q: 如何在主进程中，开启子进程，并且在子进程运行target_function

# if __name__ == "__main__":
#     import time 
#     engine = ProxyEngine()
#     mode = "1"
#     engine.start_proxy_process(mode)

#     engine.stop_proxy_process()


#     time.sleep(10)
#     engine.stop_proxy_process()

#     atexit.register(engine.stop_proxy_process)
