from utils import *
from rules.check_block_websites_rules import get_block_websites_rules_list
from rules.check_filter_elements_rules import get_filter_elements_rules_map
from mitmproxy import http, ctx
from bs4 import BeautifulSoup

# TODO:MyBlocker只在初始化时从规则文件加载数据，但无法实时感知RulesEngine的更新
#      （改成用规则字典共享规则数据，代替文件读取）
# TODO:用户输入验证不足，只有strip()处理，缺少对规则（URL、CSS）正确性的检验，就直接BeautifulSoup.select()
# TODO:使用mitmproxy默认需要用户手动安装CA证书，添加证书安装指南
# TODO:使用flow.response.text直接读写有编码风险
# TODO:类型检查过于简单，没有判断 HTML 压缩 + MIME 
# TODO:使用BeautifulSoup的全解析可能很慢
# TODO:BS4的select()可能抛出SelectorSyntaxError异常，但没有捕获


# 规则文件路径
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
        if "blocker_mode" in updates:
            self.blocker_mode = ctx.options.blocker_mode
            # print(f"当前模式已设置为: {self.blocker_mode}")

    def request(self, flow: http.HTTPFlow):
        if self.blocker_mode == "2":
            flow.request.headers.pop('Accept-Encoding', None)

        if self.blocker_mode == "1":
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