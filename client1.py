import socket
import pwinput
import json
ClientMultiSocket = socket.socket()
host = '127.0.0.1'
port = 2004
currentDir = ""
print('Waiting for connection response')
try:
    ClientMultiSocket.connect((host, port))
except socket.error as e:
    print(str(e))
res = ClientMultiSocket.recv(1024)

accept = False
userName = ""
while True:
    userName = input("Enter Your Username :: ")
    password = pwinput.pwinput()
    credentials = {"username": userName, "pass": password}
    ClientMultiSocket.send(str.encode(json.dumps(credentials)))
    res = ClientMultiSocket.recv(1024)
    res = res.decode('utf-8')
    res = eval(res)
    print("Server Message :: ", res[1])
    if res[0]:
        accept == True
        if res[2] == "":
            currentDir = "root"
        else:
            currentDir = res[2]
        break

choice = -1

while(True):
    print("\n----------------FILE MANAGEMENT SYSTEM---------------\n")
    print("1- Create File             2- Delete File")
    print("3- Make Directory          4- Change Directory")
    print("5- Move File               6- Open File")
    print("7- Close File              8- Write to File (Append Mode)")
    print("9- Write At Position      10- Read from File (Sequential Access")
    print("11- Move Within File      12- Read From File At Position ")
    print("13- Truncate File         14- Show Memory Map")
    print("0- EXIT")
        
    print(f"\nCurrent Directory : {currentDir}")
    print("\n-------------------------------------------------------\n")
    
    choice = input("Enter choice: ")
    choice = int(choice)
    
    if choice == 1:
        fName = input( "Enter File Name: ")
        request = {"command": 1, "fName": fName, "userName": userName}
    elif choice == 2:
        fName = input("Enter File Name to delete: ")
        request = {"command": 2, "fName": fName, "userName": userName}
    elif choice == 3:
        dirName = input("Enter Directory Name to Create: ")
        request = {"command": 3, "dirName": dirName, "userName": userName}
    elif choice == 4:
        dirName = input( "Enter directory Name to Change: ")
        request = {"command": 4, "dirName": dirName, "userName": userName}
    elif choice == 5 :
        fName = input("Enter file name you want to move: ")
        mvPath = input( "Enter directory where you want to move:")
        request = {"command": 5, "fName": fName, "path": mvPath, "userName": userName}
    #     #For moving the file from src to dest.
    #     fname = input( "Enter file name you want to move: ")
    #     z = getDirectory(memory_map, currentDir)["FILES"].get(fname, 0)
        
    #     #checking if file really exists else moving it  to destination in directory
    #     if  z==0:
    #         print("This file does not exist")
    #     else:
    #         mvPath = input( "Enter directory where you want to move:")
    #         if(mvPath=="root"):
    #             mvPath = ""
    #         x = checkPath(memory_map, mvPath)
            
    #         #Checking if Directory really exists:
    #         if x == 0:
    #             print("No such directory found where you want the file to move\n")
    #         else:    
    #             y = getDirectory(memory_map, mvPath)["FILES"].get(fname,0)
    #             if y == 0:
    #                 #checking if required file is already there:
    #                 mvFile(fname,mvPath)
    #             else:
    #                 print("File ALready Exists!!")
    #                 yesOrNo = input("Do You Want to replace it?(1 for Yes 0 for No): ")
    #                 if yesOrNo:
    #                     mvFile(fname,mvPath)
    #                 else:
    #                     print("Operation Completed Successfully!")
    elif choice == 6 :
        fName = input("Enter file to Open: ")
        mode = input("Enter mode (r: Read, w: Write) : ")
        request = {"command": 6, "fName": fName, "mode": mode, "userName": userName}
    elif choice == 7 :
        fName = input("Enter file to Close: ")
        request = {"command": 7, "fName": fName, "userName": userName}
    elif choice == 8 :
        fName = input("Enter File Name to Write into: ")
        text = input("Enter Text to Write to File: ")
        request = {"command": 8, "fName": fName, "text":text, "userName": userName}
    elif choice == 9 :
        fName = input("Enter File Name to Write into: ") 
        pos = input("Enter position to write at: ")
        text = input("Enter text: ")
        request = {"command": 9, "fName": fName, "pos": pos, "text":text, "userName": userName}
    elif choice == 10 :
        print("----READING FROM FILE----")
        fName = input("Enter File Name to Read From: ")
        request = {"command": 10, "fName": fName, "userName": userName}
    elif choice == 11 :
        fName = input("Enter File Name to Read at: ")
        start = input("Enter starting location: ")
        size = input("Enter size of text: ")
        request = {"command": 12, "fName": fName, "start": start, "size":size, "userName": userName}
    elif choice == 12 :
        fName = input("Enter File Name to Write into: ")
        start = input("Enter starting location: ")
        target = input("Enter target location: ")
        size = input("Enter the size of text: ")
        request = {"command": 11, "fName": fName, "start": start, "target":target, "size":size, "userName": userName}
    elif choice == 13 :
        fName = input("Enter File Name to Truncate: ")
        size = input("Enter size to truncate: ")
        request = {"command": 13, "fName": fName, "size":size, "userName": userName}
    elif choice == 14 : 
        request = {"command": 14, "userName": userName}
    elif choice == 0:
        print("Program Terminated!")
        request = {"command": 0}
    else:
        print("Invalid Choice!!")
        continue
    
    ClientMultiSocket.send(str.encode(json.dumps(request)))
    if choice == 0:
        break
    res = ClientMultiSocket.recv(1024)
    res = res.decode('utf-8')
    res = eval(res)
    print(res[0])
    if res[1] == "":
        currentDir = "root"
    else:
        currentDir = res[1]

ClientMultiSocket.close()