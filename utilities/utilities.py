import os
prefix="\033[90m" ## for special colour of logs in hte terminal 
suffix="\033[0m"

def log(text):
    print(f" {prefix}{text}{suffix}")