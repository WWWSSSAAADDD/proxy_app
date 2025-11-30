import sys
import os
from rules import add_block_websites_rules
from rules import add_filter_elements_rules


def get_real_path(relative_path):
    
    # 1.try exe's path
    # 2.if error, then try .py's path
    # 3.return the path

    base_path = ""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(__file__)
        base_path = os.path.dirname(base_path)
    return os.path.join(base_path, relative_path)


block_websites_rules_filepath = get_real_path("rules/block_websites_rules.txt")
filter_elements_rules_filepath = get_real_path("rules/filter_elements_rules.txt")


def add_rules_function():
    print("（输入DONE 或者 换行 则可退出添加规则模式）")
    mode = input("输入1选择添加网址屏蔽规则模式、输入2选择添加元素屏蔽规则模式：")


    if mode == "DONE" or mode == "":
        return
    elif mode == "1":
        add_block_websites_rules.add_rules_process(block_websites_rules_filepath)
    elif mode == "2":
        add_filter_elements_rules.add_rules_process(filter_elements_rules_filepath)
    else:
        print("无效输入,即将退出")
