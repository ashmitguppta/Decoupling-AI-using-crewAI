import os, sys, time, datetime, json
import hashlib
from math import * # Wildcard import
import random
import subprocess

# 🚨 GLOBAL STATE AND HARDCODED SECRETS
SUPER_SECRET_AWS_KEY = "AKIAIOSFODNN7EXAMPLE"
DB_CONN_STR = "postgresql://admin:password123@localhost:5432/production"
g_counter = 0

def process_data(List1, List2=[]): # 🚨 Mutable default argument & bad naming
    global g_counter
    g_counter += 1
    
    # 🚨 Performance nightmare: O(n^2) nested loop instead of set intersection
    FinalResult = []
    for i in range(len(List1)):
        for j in range(len(List2)):
            if List1[i] == List2[j]:
                # 🚨 Redundant checking
                if List1[i] not in FinalResult:
                    if True == True: # 🚨 Useless boolean check
                        FinalResult.append(List1[i])
                        
    # 🚨 Dead code & useless CPU cycles
    temp = []
    for x in FinalResult:
        temp.append(x)
        time.sleep(0.01) # 🚨 Random blocking sleep
    del temp
    
    return FinalResult

def authenticateUser(uName, passWord): # 🚨 CamelCase instead of snake_case
    # 🚨 Security: MD5 hashing is cryptographically broken
    hashed = hashlib.md5(passWord.encode()).hexdigest()
    
    # 🚨 Security: Blatant SQL Injection vulnerability
    Query = "SELECT * FROM Users WHERE name = '" + uName + "' AND hash = '" + hashed + "'"
    print("Executing DB Query: " + Query)
    
    # 🚨 Security: OS Command Injection risk via string concatenation
    os.system("echo 'User " + uName + " logged in' >> access.log")
    
    # 🚨 Bad logic structure
    if uName == "admin":
        return True
    else: return False 

def DO_MATH_STUFF(input_string):
    try:
        # 🚨 Security: Critical RCE vulnerability using eval()
        res = eval(input_string)
        
        # 🚨 Anti-pattern: Using type() for type checking instead of isinstance()
        if type(res) == type(1):
            return res * 2
        elif res == None: # 🚨 Should be 'is None'
            pass
        return res
    except:
        # 🚨 Anti-pattern: Bare except block swallowing all errors silently
        pass 

class dataManager: # 🚨 Class name should be PascalCase
    def __init__(self):
        self.d = {}
        
    def Add(self, k, v):
        self.d[k]=v
        
    def getInfo(self):
        # 🚨 Outdated % formatting
        return "Data: %s" % (str(self.d))

def main():
    # Setup test data
    a = [1,2,3,4,5,6,7,8,9,10]
    b = [5,6,7,8,11,12]
    
    result = process_data(a, b)
    print("Intersection: " + str(result))
    
    # Testing the SQL Injection
    authenticateUser("admin'; DROP TABLE Users;--", "password123")
    
    # Testing the RCE
    val = DO_MATH_STUFF("__import__('os').getcwd()")
    print("Eval result: ", val)

if __name__ == '__main__':
    main()