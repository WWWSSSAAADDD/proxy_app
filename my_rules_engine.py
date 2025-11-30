from multiprocessing import Queue
import time
from typing import Dict
from rules import check_block_websites_rules
from rules import check_filter_elements_rules
import utils


# TODO:在refresh_website_rules_file,refresh_elements_rules_file
#      等文件IO方法中缺少异常处理，不会返回报错日志
# TODO:文件读写频率高，每次删除增加规则都会重写整个文件（添加一个保存规则功能，在关闭程序或者保存规则时在重写文件）
# TODO:proxy_engine,rules_engine规则同步效率低（改成共享规则数据）（multiprocessing.Manager().dict()在主进程gui和代理进程proxy之间共享数据)
# TODO:未采用原子写入，可能损坏规则文件（采用temp文件 + replace）
# TODO:add_elements_rules未验证CSS selector正确性
# TODO:remove_website_rules,remove_element_rules无异常处理（空文件，解码失败，路径不存在）
# TODO:用json代替txt文件存储规则
# TODO:加入规则版本控制，避免误删




website_rules_filepath = utils.block_websites_rules_filepath
elements_rules_filepath = utils.filter_elements_rules_filepath

class RulesEngine:

    def __init__(self):

        self.log_message_queue = Queue()

        self.rules_dict = {}
        self.website_key = "websites"
        self.element_key = "elements"

        self.initialize_rules_dict(website_rules_filepath, elements_rules_filepath)

        pass

    def initialize_rules_dict(self, websites_rules_filepath, elements_rules_filepath):
        """
        # initialize_rules_dict:
        #   parameters: websites_rules_filepath, elements_rules_filepath
        #   process: get list of each file, and add them into dict
        """
        self.websites_rules_filepath = websites_rules_filepath
        self.elements_rules_filepath = elements_rules_filepath

        websites_rules_list = check_block_websites_rules.get_block_websites_rules_list(websites_rules_filepath)

        elements_rules_map = check_filter_elements_rules.get_filter_elements_rules_map(elements_rules_filepath)
        elements_rules_list = []
        for first_ele in elements_rules_map:
            for second_ele in elements_rules_map[first_ele]:
                elements_rules_list.append((first_ele, second_ele))
        
        self.rules_dict[self.website_key] = websites_rules_list
        self.rules_dict[self.element_key] = elements_rules_list



    def get_all_rules(self) -> Dict[str, list]:
        """get_all_rules -> Dict[str, list]"""

        
        return self.rules_dict

    def add_website_rules(self, url: str):
        """
        # add_website_rules: 
        #   parameters:url: str
        #   process: add rules into Dict
        # 
        """

        url = url.strip()
        if url not in self.rules_dict[self.website_key]:
            self.rules_dict[self.website_key].append(url)
        
        self.refresh_websites_rules_file()
        
        self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + f": 已添加屏蔽网址规则 {url}")


    def add_elements_rules(self, url: str, css: str):
        """
        # add_elements_rules
        #   parameters: url: str, css: str
        #   process: add rules into Dict
        """
        url = url.strip()
        css = css.strip()

        if not url or not css:
            return

        to_add = (url, css)
        if to_add not in self.rules_dict[self.element_key]:
            self.rules_dict[self.element_key].append(to_add)

        self.refresh_elements_rules_file()
        
        self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + f": 已添加屏蔽元素规则 {url} | {css}")


    def remove_website_rules(self, element_to_remove):
        """
        # remove_website_rules  
        #   parameters: element_to_remove: str
        #   process: remove elements in list_to_removed from Dict
        """
        
        element_to_remove = element_to_remove.strip()
        if element_to_remove not in self.rules_dict[self.website_key]:
            return

        self.rules_dict[self.website_key].remove(element_to_remove)

        self.refresh_websites_rules_file()

        self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + f": 已移除屏蔽网址规则 {element_to_remove}")

        pass

    def remove_elements_rules(self, element_to_remove):
        """"
        # remove_elements_rules
        #   parameters: element_to_removed: tuple containing two str
        #   process: remove elements in list_to_removed from Dict
        """
        
        # self.refresh_elements_rules_file()

        if element_to_remove not in self.rules_dict[self.element_key]:
            return

        self.rules_dict[self.element_key].remove(element_to_remove)
        
        self.refresh_elements_rules_file()

        self.add_log_message(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()) + f": 已移除屏蔽元素规则 {element_to_remove[0]} | {element_to_remove[1]}")

        pass

    def refresh_websites_rules_file(self):
        """
        # refresh_website_rules_file
        #   parameters: none
        #   process: re-write the file in the filepath by iterate Dict
        """
        with open(self.websites_rules_filepath, "w") as f:
            for website_rule in self.rules_dict[self.website_key]:
                print(f"{website_rule}\n", file=f)

        pass

    def refresh_elements_rules_file(self):
        """
        # refresh_elements_rules_file
        #   parameters: none
        #   process: re-write the file in the filepath by iterate Dict
        """
        # print("现在位于refresh_elements部分")
        with open(self.elements_rules_filepath, "w") as f:
            for element_rule in self.rules_dict[self.element_key]:
                print(f"{element_rule[0]}##{element_rule[1]}\n", file=f)

        pass

    # gui日志功能：查询log_message_queue, get item, show in rules_log_area
    def add_log_message(self, message: str):
        self.log_message_queue.put(message)


# Debug
#
# if __name__ == '__main__':
#     rule_engine = RulesEngine()
#     print(rule_engine.rules_dict)
#     print("\n\n\n")

#     rule_engine.add_elements_rules("example1.com", "whatever-css")
#     print(rule_engine.rules_dict)
#     print("\n\n\n")

#     rule_engine.remove_elements_rules(("example1.com", "whatever-css"))
#     print(rule_engine.rules_dict)
#     print("\n\n\n")

#     rule_engine.add_website_rules("example1.com")
#     print(rule_engine.rules_dict)
#     print("\n\n\n")

#     rule_engine.remove_website_rules("example1.com")
#     print(rule_engine.rules_dict)
#     print("\n\n\n")

    