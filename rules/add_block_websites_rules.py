from rules.check_block_websites_rules import get_block_websites_rules_list
from rules.check_block_websites_rules import print_block_websites_rules


def add_input_into_file(filepath):

    # input "" or "DONE" to stop
    # get domain input
    # write it into the file

    with open(filepath, "a") as f:

        while True:
            domain = input("请输入域名（例如bilibili.com）：")
            if domain in ["DONE", ""]:
                break
            print("\n")

            block_websites_rules = get_block_websites_rules_list(filepath)
            if domain in block_websites_rules:
                print("您添加的域名已经在屏蔽规则中,本次添加无效")
            else:
                print("屏蔽网址添加成功")            
                print("\n" + domain, file=f)
    pass
    return


def add_rules_process(filepath):
    
    # get input and write it into the block_websites_rules.txt
    # (询问是否需要检查block_website_rules.txt)
    # read txt and get a content string
    # convert string into the rules_list
    # print out the rules_list
    
    # 提示语：
    #   正在添加屏蔽元素规则
    #   换行 或者 输入DONE 停止
    
    print("正在添加屏蔽网址规则......")
    print("（换行 或者 输入DONE 即可退出）")
    print("\n")

    add_input_into_file(filepath)

    print("\n")
    print("是否想要检查屏蔽网址规则：")
    print("（输入yes 或者 其他）")
    want_to_check_rules = input()

    if want_to_check_rules.strip().upper() == "YES":
        print_block_websites_rules(filepath)
    else:
        print("由于您未输入yes，选择不查看规则")


    print("\n" + "网址屏蔽规则添加结束" + "\n")
    return