import socket
import json
import threading
import fileSystem

credentials = {"Hamid": "Hello", "Waleed": "Hi", "Ehsan":"123", "Laaraib": "567"}
threadCount = 0

def credentialChecker(data):
    flag = False
    dData = json.loads(data.decode())
    
    if dData["username"] in credentials.keys():
        if dData["pass"] == credentials[dData["username"]]:
            response = 'Successfully Login'
            flag = True        
        else:
            response = 'Password Incorrect'
    else:
        response = 'Username not Exist'    
    return flag, response

def threadFunction(Client):
    Client.send(str.encode('Server is working:'))
    userName = ""
    current_dir = ""
    while(True):
        data = Client.recv(2048)
        flag, response_msg = credentialChecker(data)
        response = [flag, response_msg]
        if flag:
            userName = json.loads(data.decode())["username"]
            current_dir = fileSystem.initialize(userName)
            response.append(current_dir)
            response = str(response)
            Client.sendall(str.encode(response))
            break
        else:
            response = str(response)
            Client.sendall(str.encode(response))
    
    while(True):
        data = Client.recv(2048)
        dData = json.loads(data.decode())
        if int(dData["command"])==0:
            break
        buff = fileSystem.fileSystem(dData)
        response = [buff, fileSystem.currentDir[userName]]
        response = str(response)
        Client.sendall(str.encode(response))
    fileSystem.cleanCache(userName)
    Client.close()

ServerSideSocket = socket.socket()
host = '127.0.0.1'
port = 2004
try:
    ServerSideSocket.bind((host, port))
except socket.error as e:
    print(str(e))
print('Socket is listening..')
ServerSideSocket.listen(5) 

while True:
    Client, address = ServerSideSocket.accept()
    print('Connected to: ' + address[0] + ':' + str(address[1]))
    x = threading.Thread(target=threadFunction, args=(Client, ))
    x.start()
    threadCount += 1
    print('Thread Number: ' + str(threadCount))
    if threadCount==5:
        break

if len(threading.enumerate())==0:
    ServerSideSocket.close()