from rules.check_filter_elements_rules import get_filter_elements_rules_list
from rules.check_filter_elements_rules import print_filter_elements_rules
from rules.check_filter_elements_rules import get_filter_elements_rules_map

def add_input_into_file(filepath):

    # input for domain and selector
    # add them into file
    # check DONE and "" to exit
    
    filter_elements_rules = get_filter_elements_rules_list(filepath)
            
    with open(filepath, "a") as f:

        while True:
            domain = input("请输入域名（例如bilibili.com）：")
            if domain.upper() in ["DONE", ""]:
                break
            selector = input("请输入元素选择器（请严格按照教程输入选择器）：")
            if selector.upper() in ["DONE", ""]:
                break
            print("\n")
            
            
            if (domain + "##" + selector) in filter_elements_rules:
                print("您添加的元素已经在屏蔽规则中，本次添加无效")
            else:
                print("屏蔽元素添加成功")
                print(domain + "##" + selector, file=f)

    return
            

def add_rules_process(filepath):

    # get input 
    # -- add into rules.txt 
    # -- (read from rules.txt 
    #   -- convert string into list 
    #   -- print out the list to comfirm it)


    # 提示语：
    #   正在添加屏蔽元素规则
    #   换行 或者 输入DONE 停止
    
    print("正在添加屏蔽元素规则......")
    print("（换行 或者 输入DONE 即可退出）")
    print("\n")

    add_input_into_file(filepath)

    print("\n")
    print("是否想要检查屏蔽元素规则：")
    print("（输入yes 或者 其他）")
    want_to_check_rules = input()

    if want_to_check_rules.strip().upper() == "YES":
        
        print(get_filter_elements_rules_map(filepath))
        
        
        print_filter_elements_rules(filepath)
    else:
        print("由于您未输入yes，选择不查看规则")

    print("\n" + "元素屏蔽规则添加结束" + "\n")
    return