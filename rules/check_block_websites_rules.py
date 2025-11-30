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

    block_websites_rules_list = []

    dirty_rules_list = content.split("\n")

    for dirty_rule in dirty_rules_list:
        clean_rule = dirty_rule.strip()
        if clean_rule != "":
            block_websites_rules_list.append(clean_rule)
    
    return block_websites_rules_list


def get_block_websites_rules_list(filepath):

    content_string = read_the_whole_file(filepath)
    block_websites_rules_list = convert_string_into_list(content_string)
    
    return block_websites_rules_list


def print_block_websites_rules(filepath):

    # read the file and get a content string
    # convert the string into a rules_list
    # print out the rules_list

    print("您的网址屏蔽规则如下：")
    rules_list = get_block_websites_rules_list(filepath)
    print(rules_list)

    return