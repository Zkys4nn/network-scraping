import os
import shutil
import time

def controller():
    time.sleep(2)
    for root, dirs, _ in os.walk('controller'):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                pycache_path = os.path.join(root, dir_name)
                shutil.rmtree(pycache_path)

def dbs():
    time.sleep(2)
    for root, dirs, _ in os.walk('dbs'):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                pycache_path = os.path.join(root, dir_name)
                shutil.rmtree(pycache_path)
            else:
                break

def read():
    time.sleep(2)
    for root, dirs, _ in os.walk('read'):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                pycache_path = os.path.join(root, dir_name)
                shutil.rmtree(pycache_path)
            else:
                break

def convert():
    time.sleep(2)
    for root, dirs, _ in os.walk('controller/convert'):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                pycache_path = os.path.join(root, dir_name)
                shutil.rmtree(pycache_path)
            else:
                break

if __name__ == '__main__':
   controller()
   dbs()
   read()
   convert()