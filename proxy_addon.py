from utils import *
from rules.check_block_websites_rules import get_block_websites_rules_list
from rules.check_filter_elements_rules import get_filter_elements_rules_map
from mitmproxy import http, ctx
from bs4 import BeautifulSoup

# rules_filepath
block_websites_rules_path = get_real_path("rules/block_websites_rules.txt")
block_websites_rules_list = get_block_websites_rules_list(block_websites_rules_path)

filter_elements_rules_path = get_real_path("rules/filter_elements_rules.txt")
filter_elements_rules_map = get_filter_elements_rules_map(filter_elements_rules_path)

# print(block_websites_rules_list)

class MyBlocker:
    default_mode = "1"
    def __init__(self):
        self.blocker_mode = MyBlocker.default_mode

    def load(self, loader):
        loader.add_option(
            name="blocker_mode",
            typespec=str,
            default="1",
            help="1: Block URL, 2: Block Element",
        )

    def configure(self, updates):
        # 关键修改：检查 "blocker_mode"
        if "blocker_mode" in updates: # <--- 修改点
            # 关键修改：从 ctx.options 读取 "blocker_mode"
            self.blocker_mode = ctx.options.blocker_mode # <--- 修改点
            # print(f"当前模式已设置为: {self.blocker_mode}")

    def request(self, flow: http.HTTPFlow):
        # 根据修改后的变量名检查
        if self.blocker_mode == "2": # <--- 修改点
            flow.request.headers.pop('Accept-Encoding', None)

        if self.blocker_mode == "1": # <--- 修改点
            host = flow.request.host
            for domain in block_websites_rules_list:
                if host == domain or host.endswith("." + domain):
                    # print(f"[模式1] 拦截请求：{flow.request.url}")
                    flow.response = http.Response.make(403)
                    return

    def response(self, flow: http.HTTPFlow):

        # check the mode ; check the Content-Type ; check whether domain in host
        # 
        # get soup
        # find the selectors to be blocked in this domain through dictionary
        # get elements with selector above in the soup
        # modify the style
        #
        # if soup is modified, modify the flow.response.text

        if self.blocker_mode == "1":
            return
        
        if "text/html" not in flow.response.headers.get("Content-Type", ""):
            return
        
        host = flow.request.host
        selectors_to_apply = []

        for domain in filter_elements_rules_map:
            if host == domain or host.endswith("." + domain):
                selectors_to_apply = filter_elements_rules_map[domain]

        if not selectors_to_apply:
            return

        soup = BeautifulSoup(flow.response.text, "html.parser")
        soup_is_modified = False
        
        for selector in selectors_to_apply:
            elements = soup.select(selector)
            for element in elements:
                element["style"] = "display:none !important;"
                soup_is_modified = True

        if soup_is_modified:
            flow.response.text = str(soup)


# addons = [
#     MyBlocker()
# ]



# 屏蔽功能相关 TODO: 
# 屏蔽动态元素、 
# √ 读取rules文件、 （Python IO的知识）
# √ 简单的选取元素方法 ：一个方法：教用户使用开发者模式，用箭头选择特定元素，尝试屏蔽（无效则选择“父类”屏蔽）
# √ 简单的添加rules方法：域名 + 元素选择器（开发者模式直接 copy selector 就可以了）
# 设计默认规则（供用户选择的初始模式）
# 
# 应用使用相关 TODO：
# √ 打包成.exe文件、
# 自动开启|关闭代理服务器、
# 应用自启动功能、
# 允许设置应用生效时间（星期几，几点到几点）
#
# 性能优化相关 TODO：
# √ 只在特定网址进行元素屏蔽（由rules中前面的域名决定）
#
# 强制功能相关 TODO：
# 强制弹窗功能（附带暂时关闭功能）、
# 无法用一般途径关闭（只能在任务管理器关闭）