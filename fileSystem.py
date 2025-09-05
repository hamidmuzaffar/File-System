"""
    Hamid Muzaffar Khan 356209
    BSCS10-B 
"""

import json
from datetime import datetime
import math
import sys
from threading import Semaphore
from io import StringIO


#creating dictionary datastructure with FILES key contains files of a Directory 
memory_map = {"FILES":{}} 

# stores the current path for every user
# currentDir[str(processID)] is the process's current Dir
currentDir = {}

#store the opened file names of every process
fileOpenTable = {}

userSempahores = {}     

#make block with specific structure in dictionary
block_list = []
for i in range(1000):
    block_list.append({"id":"", "status":0, "data":""})

#make the memory blocks
memory_blocks = {"free":list(range(1000)), "occupied":list(), "freeStorage":16000, "occupiedStorage":0, "blocks": block_list}

#getTime() function to update createdAt and updatedAt time of File
def getTime():
    return datetime.now().strftime("%H:%M:%S")

#getDirectory is to get specfic directory's dictionary
def getDirectory(dictionary, path):
    if(path!=""):    
        for item in path.split("/"):
            dictionary = dictionary[item]
    return dictionary
        
#check whether a given path exists or not
def checkPath(dictionary, path):
    #if directory is root no need to check
    if path=="":
        return dictionary
    #indication for the wrong path
    correctPath = ""
    for item in path.split("/"):
        try:
            dictionary = dictionary[item]
        except:
            print(item, "is not found at ",correctPath, "\n")
            return 0
        correctPath = item + "/"
    return dictionary

#------------------------All Functions Definitions------------------------

# 1) Create File Method
def createFile(fName, processID):
    global currentDir
    # check if the file already exists in the current Directory
    if(getDirectory(memory_map, currentDir[str(processID)])["FILES"].get(fName,0) != 0): 
        print(f"File {fName} already exists!")
    else:
        #go to the given directory's dictionary and make file there in FILES dict
        getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName] = { "File Size": 0, "File Data" : list(), "createdAt": getTime(), "updatedAt": getTime()}
        print(f"File Created Successfully by {processID}")

 
# 2) Delete File Method
def deleteFile(fName, processID): 
    global currentDir, memory_map, memory_blocks
    # First close the file then delete it from the system
    close(fName, processID)
    # check if the file exists
    x = getDirectory(memory_map, currentDir[str(processID)])["FILES"].get(fName,0) 
    
    if( x == 0 ):
        print(f"File {currentDir['Thread # ' + str(processID)]}/{fName} Not Found!!") #if not exists
    else:
        # free all the frames/blocks occupied by given file
        for frame in getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]:
            memory_blocks["blocks"][frame]["data"] = ""
            memory_blocks["blocks"][frame]["status"] = 0
            memory_blocks["blocks"][frame]["id"] = ""
            memory_blocks["free"].append(frame)
            memory_blocks["occupied"].remove(frame)
        #set the memory credentials here
        memory_blocks["freeStorage"]+=int(getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"])
        memory_blocks["occupiedStorage"]-=int(getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"])
        #At the end Delete the given File
        del getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]      # deletes the given file
        print("File Deleted Successfully")

# 3) Make Directory Method        
def mkDir(dirName, processID):
    global currentDir, memory_map
    if dirName not in getDirectory(memory_map, currentDir[str(processID)]).keys():    
        #if current directory is root just make use of memory_map
        if(currentDir[str(processID)] == ""):
            memory_map[dirName] = {"FILES":{}}    # creating an empty directory 
        #otherwise get to the current directory's dict and make there a directory
        else:
            getDirectory(memory_map, currentDir[str(processID)])[dirName] = {"FILES":{}}    # creating an empty directory (nested dictionary)
        print("Directory Created Successfully")
    else:
        print("Directory Already Existed")

# 4) Change Directory Method
def chDir(path, processID):
    #change directory by given proper path
    global currentDir, memory_map
    if(path=="root"): #if path is root
        currentDir[str(processID)] = ""
        print("Current Directory is Root")
        
    #checkPath if exists then change currentDir path
    y = checkPath(memory_map, path)    
    if( y == 0):  # if directory not found
        print("Directory Not Found!!")
    else:
        # chaning current Directory
        currentDir[str(processID)] = path
        print(f"Current Directory: {currentDir[str(processID)]}")

        
# 5) Move file method: Moving a file without moving content
def mvFile(fName, path,  processID):
    global memory_map, currentDir
    # For moving the file from src to dest.
    z = getDirectory(memory_map, currentDir[str(processID)])["FILES"].get(fName, 0)

    #checking if file really exists else moving it  to destination in directory
    if  z==0:
        print("This file does not exist")
    else:
        if(path=="root"):
            path = ""
        x = checkPath(memory_map, path)
        
        #Checking if Directory really exists:
        if x == 0:
            print("No such directory found where you want the file to move\n")
        else:    
            y = getDirectory(memory_map, path)["FILES"].get(fName,0)
            if y == 0:
                #checking if required file is already there:
                getDirectory(memory_map, path)["FILES"][fName] = getDirectory(memory_map, currentDir[str(processID)])["FILES"].pop(fName)
                blocks = getDirectory(memory_map, path)["FILES"][fName]["File Data"]
                for block in blocks:
                    memory_blocks["blocks"][block]['id'] = path + "/" + fName
                print(f"{fName} Moved to {path} Successfully\n")
            else:
                print("File ALready Exists!!")
                yesOrNo = input("Do You Want to replace it?(1 for Yes 0 for No): ")
                if yesOrNo:
                    getDirectory(memory_map, path)["FILES"][fName] = getDirectory(memory_map, currentDir[str(processID)])["FILES"].pop(fName)
                    print(f"File: {fName} replaced Successfully")                    
                else:
                    print("Operation Completed Successfully!")

    # mvFile(fName,path)
    #remove from currentDir dictionary and add it to path's dict
    
# 6) Open FIle Method
def Open(fName, mode, processID):
    global fileOpenTable, currentDir, memory_map, userSempahores
    
    # get() method will return 0 if fName (given as key) does not exist,
    # else it will return the values of fName(key)
    x = getDirectory(memory_map, currentDir[str(processID)])["FILES"].get(fName,0)
    
    # check if the file exists
    if( x == 0 ):
        print("File ", currentDir[str(processID)] + "/" + fName, " Not Found!!")
    else:
        fileID = currentDir[str(processID)] + "/" + fName
        if fileID not in fileOpenTable.keys():
            if userSempahores[str(processID)]._value==0:
                print("Limit Reaches!!! Close a File First!!!")
                return
            userSempahores[str(processID)].acquire()
            s = Semaphore(3)
            s.acquire()
            fileOpenTable[str(fileID)] = [[(str(processID), mode)], s]
            print("File Opened Successfully!")
        else:
            result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
            if (str(processID), mode) in fileOpenTable[str(fileID)][0]:
                print("File Already Opened in desired Mode!")
            elif(len(result)!=0):
                i = fileOpenTable[str(fileID)][0].index(result[0])
                fileOpenTable[str(fileID)][0][i] = (str(processID), mode)
                print(f"{fName}, Mode Changed from {result[0][1]} to {mode}")
            else:
                if userSempahores[str(processID)]._value==0:
                    print("Limit Reaches!!! Close a File First!!!")
                    return
                userSempahores[str(processID)].acquire()
                if(mode == "r"): 
                    print("File Opened in Read Mode!\n")    
                elif(mode == "w"):
                    print("File Opened in Write Mode!\n")
                else:
                    # file is not opened
                    print("Invalid Mode File cannot be opened!")
                    return
                fileOpenTable[str(fileID)][1].acquire()
                fileOpenTable[str(fileID)][0].append((str(processID), mode))

# 7) CLose File Method
def close(fName, processID):
    global currentDir, fileOpenTable, userSempahores
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print("No Such File Opened by any User.")
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        for element in result:
            fileOpenTable[str(fileID)][0].remove(element)
        print(f"File {fName}, Closed Sucessfully")
        userSempahores[str(processID)].release()
        fileOpenTable[str(fileID)][1].release()
        if len(fileOpenTable[str(fileID)][0]) == 0:
            del fileOpenTable[str(fileID)]
        
# 8) Write to File Method (Append Mode)
def write_to_file(fName, text, processID):
    global memory_blocks, currentDir, memory_map, fileOpenTable
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print(f"No such File is Opened by the User {processID}.")
        return
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        else:
            if result[0][1]!="w":
                print(f"File is Opened but not in write mode!")
                return
    
    li_lenght = len(getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"])
    if li_lenght>0:
        last_segment = getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"][li_lenght-1]
        last_segment_len = len(memory_blocks["blocks"][last_segment]["data"])
        remaining_segment = 16 - last_segment_len
        memory_blocks["blocks"][last_segment]["data"] = memory_blocks["blocks"][last_segment]["data"] + text[0: remaining_segment]
        text = text[remaining_segment:]
        
    #calculate no. of segments to store given text
    segments = math.ceil(len(text)/16)
    
    #if that number of segments not available it will return flag and not store data 
    if len(memory_blocks["free"]) > segments:
        # append the text at the end
        #assign blocks to each segment of text
        for i in range(segments):
            memory_blocks["blocks"][memory_blocks["free"][i]]["data"] = text[i*16:(i*16)+16]
            memory_blocks["blocks"][memory_blocks["free"][i]]["status"] = 1
            memory_blocks["blocks"][memory_blocks["free"][i]]["id"] = currentDir[str(processID)] + "/" + fName
            memory_blocks["occupied"].append(memory_blocks["free"][i])
            getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"].append(memory_blocks["free"][i])
            memory_blocks["free"].pop(i)
        
        getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"] += segments*16
        memory_blocks["freeStorage"] -= segments*16
        memory_blocks["occupiedStorage"] += segments*16
        sorted(memory_blocks["free"])
        sorted(memory_blocks["occupied"])
        print("File Written Successfully\n")
        getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["updatedAt"] = getTime()
        print("Written Successfully")
    else:
        print("Not Enough Space!")

# 9) Write to File Method (At Specified Location)
def write_to_file_at(fName, write_at, text, processID):
    global memory_blocks, currentDir, memory_map, fileOpenTable
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print(f"No Such File is Opened by the User {processID}.")
        return
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        else:
            if result[0][1]!="w":
                print(f"File is Opened but not in write mode!")
                return
    
    write_at = int(write_at)
    #get and modified text from the given segment not to get and update the whole text
    segment = math.floor(write_at/16)
    
    #write data at specified position and the original text change its position
    li = getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]
    x = ""
    #getting text from specific segment and free them
    for i in range(segment, len(li)):
        x += memory_blocks["blocks"][li[i]]["data"]
        memory_blocks["blocks"][li[i]]["data"] = ""
        memory_blocks["blocks"][li[i]]["status"] = 0
        memory_blocks["blocks"][li[i]]["id"] = ""
        memory_blocks["free"].append(li[i])
        memory_blocks["occupied"].remove(li[i])
    sorted(memory_blocks["free"])
    sorted(memory_blocks["occupied"])
    getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"] -= (len(li)-segment)*16
    memory_blocks["freeStorage"]+=(len(li)-segment)*16
    memory_blocks["occupiedStorage"]-=(len(li)-segment)*16
    getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"] = li[:segment]
    y = x
    if(len(x) > write_at-(segment*16) and (write_at-(segment*16) > 0)):
        x = x[0:write_at-(segment*16)] + text + x[write_at-(segment*16):]
    else:
        print("Index out of Range!")
        return "Index out of Range!"
    
    # re-assigning new content to the file by allowing them to get segments 
    segments = math.ceil(len(x)/16)
    if len(memory_blocks["free"]) < segments:
        print("Not Enough Space!\n")
        x = y
        return "Not Enough Space!\n"
    
    # re-assigning new content to the file by allowing them to get segments
    for i in range(segments):
        memory_blocks["blocks"][memory_blocks["free"][i]]["data"] = x[i*16:(i*16)+16]
        memory_blocks["blocks"][memory_blocks["free"][i]]["status"] = 1
        memory_blocks["occupied"].append(memory_blocks["free"][i])
        memory_blocks["blocks"][memory_blocks["free"][i]]["id"] = currentDir[str(processID)] + "/" + fName
        getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"].append(memory_blocks["free"][i])
        memory_blocks["free"].pop(i)
            
    getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"] = segments*16
    memory_blocks["freeStorage"] -= segments*16
    memory_blocks["occupiedStorage"] += segments*16
    sorted(memory_blocks["free"])
    sorted(memory_blocks["occupied"])
    print("File Written Successfully\n")
    
    print("File Written Successfully\n")
    #update the updated time
    getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["updatedAt"] = getTime()
    return "Written Successfully!"

# 10) Read from File (Sequential Access)
def read_from_file(fName, processID):    
    global memory_blocks, currentDir, memory_map, fileOpenTable
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print(f"No Such File is Opened by the User {processID}.")
        return
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        else:
            if result[0][1]!="r":
                print(f"File is Opened but not in read mode!")
                return
        
    printedText = ""
    #get txt from each segment
    for frame in getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]:
        printedText += memory_blocks["blocks"][frame]["data"]
    # read the whole content of file
    print(f"Read From File: {printedText}")


# 11) Read from File (Specified # of bytes)
def read_from_file_at(fName, start, size, processID):
    global memory_blocks, currentDir, memory_map, fileOpenTable
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print(f"No Such File is Opened by the User {processID}.")
        return
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        else:
            if result[0][1]!="r":
                print(f"File is Opened but not in read mode!")
                return
    
    size = int(size)
    start = int(start)
    file_bytes = int(getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"])
    
    #check the start and the size to read
    if(start >= 0 or (start > file_bytes)):
        #get start and end segment
        start_segment = math.floor(start/16)
        end_segment = math.floor((start+size)/16)
        # checks to ensure user enters valid size and starting location
        if( (abs(size-start) > file_bytes) or (size < 0) or (size > file_bytes) ):
            print("Invalid Size")
        else:
            li = getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]
            x = "" 
            #get all required segment's data 
            for i in range(start_segment, end_segment+1):
                x += memory_blocks["blocks"][li[i]]["data"]
            
            printedText = ""
            #print the required text from the getted data
            printedText += x[(start_segment*16)+start:(start_segment*16)+start+size]
            print(printedText)
    else:
        print("Invalid Start!")

# 12) mov within file method
def mov_within_file(fName, From, to, size, processID):
    global memory_blocks, currentDir, memory_map, fileOpenTable
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print(f"No Such File is Opened by the User {processID}.")
        return
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        else:
            if result[0][1]!="w":
                print(f"File is Opened but not in write mode!")
                return
     
    From = int(From)
    to = int(to)
    size = int(size)
     
    printedText = ""
    #get all the file data without freeing the frame
    for frame in getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]:
        printedText += memory_blocks["blocks"][frame]["data"]
        file_bytes = int(len(printedText))
     
    # checks to ensure user enters valid size and starting location
    if( (abs(size-From) > file_bytes) or (size < 0) or (size > file_bytes) ):
        print("Invalid Size")
        
        if((From > file_bytes) or (From < 0)):
            print("Invalid Starting address")
        
        if((to > file_bytes+1) or to < 0):
            print("invalid Destination Address!!")
    else:
        #forward move
        y = printedText[0:From] + printedText[From+size:to] + printedText[From:From+size] + printedText[to:]
        #write the updated data to the previously occupied frames
        for i, frame in enumerate(getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]):
            memory_blocks["blocks"][frame]["data"] = y[i*16:(i*16)+16]
        print("File Moved Successfully")
        getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["updatedAt"] = getTime()

# 13) truncate file method
def truncateFile(fName, size, processID):
    global memory_blocks, currentDir, memory_map, fileOpenTable
    fileID = currentDir[str(processID)] + "/" + fName
    if fileID not in fileOpenTable.keys():
        print(f"No Such File is Opened by the User {processID}.")
        return
    else:
        result = list(filter(lambda x: x[0] == str(processID), fileOpenTable[str(fileID)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(processID)}")
            return
        else:
            if result[0][1]!="w":
                print(f"File is Opened but not in write mode!")
                return
    
    size = int(size)
    segment = math.floor(size/16)
    #truncate data from specified segment 
    start = segment+1
    li = getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"]
    memory_blocks["blocks"][li[segment]]["data"] = memory_blocks["blocks"][li[segment]]["data"][0:(size-segment*16)]
    if memory_blocks["blocks"][li[segment]]["data"]=="":
        start = segment
    for i in range(start, len(li)):
        memory_blocks["blocks"][li[i]]["data"] = ""
        memory_blocks["blocks"][li[i]]["status"] = 0
        memory_blocks["free"].append(li[i])
        memory_blocks["occupied"].remove(li[i])
    getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Size"] -= (len(li)-(start))*16
    memory_blocks["freeStorage"]+=(len(li)-(start))*16
    memory_blocks["occupiedStorage"]-=(len(li)-(start))*16
    getDirectory(memory_map, currentDir[str(processID)])["FILES"][fName]["File Data"] = li[:start]
    print("File Truncated Successfully!\n")

# 14) Show Memory Mapmv
def show_memory_map():
    #show all the memory blocks details
    mem = memory_blocks
    print("Total Memory : ", 16000)
    print("Total Blocks in Memory", 1000)
    print("Occupied Space : ", mem["occupiedStorage"])
    print("Free Space : ", mem["freeStorage"])
    print("Occupied Blocks Details are here : ")
    for frame in mem["occupied"]:
        print(frame, " is occupied by ", mem["blocks"][frame]["id"])

#------------------------------------------------------------

def cleanCache(userName):
    red_row = []
    for fName in fileOpenTable.keys():
        result = list(filter(lambda x: x[0] == str(userName), fileOpenTable[str(fName)][0]))
        if len(result)==0:
            print(f"No Such File Opened by the User {str(userName)}")
        for element in result:
            fileOpenTable[str(fName)][0].remove(element)
        if len(fileOpenTable[str(fName)][0]) == 0:
            red_row.append(str(fName))
    for fName in red_row:
        del fileOpenTable[fName]
    del currentDir[userName]

def initialize(userName):
    if userName not in currentDir.keys():
        currentDir[userName] = ""
    if userName not in userSempahores.keys():
        userSempahores[userName] = Semaphore(5)
    return currentDir[userName]

def fileSystem(command):
    global memory_blocks, memory_map, currentDir
    
    #upload the file which contains structure and memory blocks data
    with open('./Data/file1.dat', "r", encoding="utf-8") as f:
        memory_map, memory_blocks = json.load(f)

    buffer = StringIO()    
    sys.stdout = buffer
    
    if int(command["command"])==1:
        createFile(command["fName"], command["userName"])
    elif int(command["command"])==2:
        deleteFile(command["fName"], command["userName"])
    elif int(command["command"])==3:
        mkDir(command["dirName"], command["userName"])
    elif int(command["command"])==4:
        chDir(command["dirName"], command["userName"])
    elif int(command["command"])==5:
        mvFile(command["fName"],command["path"], command["userName"])
    elif int(command["command"])==6:
        Open(command["fName"], command["mode"], command["userName"])
    elif int(command["command"])==7:
        close(command["fName"], command["userName"])
    elif int(command["command"])==8:
        write_to_file(command["fName"], command["text"], command["userName"])
    elif int(command["command"])==9:
        write_to_file_at(command["fName"], command["pos"], command["text"], command["userName"])
    elif int(command["command"])==10:
        read_from_file(command["fName"], command["userName"])
    elif int(command["command"])==11:
        read_from_file_at(command["fName"], command["start"], command["size"], command["userName"])
    elif int(command["command"])==12:
        mov_within_file(command["fName"], command["start"], command["target"], command["size"], command["userName"])
    elif int(command["command"])==13:
        truncateFile(command["fName"], command["size"], command["userName"])
    else:
        show_memory_map()
    #store the file which contains structure and memory blocks data
    j = json.dumps([memory_map, memory_blocks])
    with open('./Data/file1.dat', 'w', encoding="utf-8") as f:
        f.write(j)
        f.close()
    
    return buffer.getvalue()