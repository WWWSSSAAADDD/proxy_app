def read_the_whole_file(filepath):
    
    # open the filter_element_rules.txt
    # read it and get content string
    content = ""
    with open(filepath, "r") as f:
        content += f.read()

    return content


def convert_string_into_list(content):
    
    # convert content string into list
    # clean the list

    filter_elements_rules_list = []

    dirty_rules_list = content.split("\n")

    for dirty_rule in dirty_rules_list:
        clean_rule = dirty_rule.strip()
        if clean_rule != "":
            filter_elements_rules_list.append(clean_rule)
    
    return filter_elements_rules_list


def get_filter_elements_rules_list(filepath):

    content_string = read_the_whole_file(filepath)
    filter_elements_rules_list = convert_string_into_list(content_string)

    return filter_elements_rules_list

def get_filter_elements_rules_map(filepath):

    # get list
    # split by "##", get a list
    # list[0] is domain, list[1] is selector
                                                                                                                                                                         
    rules_list = get_filter_elements_rules_list(filepath)
    
    dictionary = {}
    for element in rules_list:
        temp_list = element.split("##")

        if len(temp_list) < 2:
            continue

        domain = temp_list[0].strip()
        selector = temp_list[1].strip()
        # print("当前的selector：" + selector)

        if domain and selector:
            if domain in dictionary:
                dictionary[domain].append(selector)
            else:
                dictionary[domain] = [selector]

    return dictionary

def print_filter_elements_rules(filepath):

    # read from filter_elements_rules.txt
    # get a string
    # convert the string into a list
    # print the list

    filter_elements_rules_list = get_filter_elements_rules_list(filepath)

    print("您的元素屏蔽规则如下：")
    print("（##左边是domain域名，右边是CSS选择器）")
    print(filter_elements_rules_list)


# rules_map = get_filter_elements_rules_map("filter_elements_rules.txt")
# print(rules_map)