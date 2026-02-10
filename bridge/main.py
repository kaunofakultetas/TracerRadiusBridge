############################################################
# Author:           Tomas Vanagas, Lukas Misiukevičius
# Updated:          2026-02-10
# Version:          2.0
# Description:      Bridge agent for Radius Logins
############################################################

import gzip
import os
import json
import requests
import time
from datetime import datetime
import pytz






# --------------------------------------
# Configuration
# --------------------------------------
config = {}
with open('/config/config.json', 'r') as f:
    config = json.load(f)





# --------------------------------------
# Settings
# --------------------------------------
pathOrigin = '/nsm/zeek/logs'
currentTime = time.time()







def sendDataToTracer():
    # ----------------------------------------------------------------------------------------------------------------
    # STEP 0: Initialize variable that will be sent to Tracer and get latest sync time
    # ----------------------------------------------------------------------------------------------------------------
    print("[*] Initializing and getting latest sync time from Tracer...")
    sendJson = {}

    response = requests.post(
        config['tracer']['tracerOnionBridgeUrl'],
        json={},
        headers={'X-API-Key': config['tracer']['tracerOnionBridgeApi']}
    )
    receivedData = json.loads(response.text)

    latestRadiusLogInTracer = "0000-00-00T00:00:00"
    if 'LatestRadiusLogin' in receivedData:
        latestRadiusLogInTracer = receivedData['LatestRadiusLogin']

    print(f"[*] Latest radius log in Tracer: {latestRadiusLogInTracer}")





    # ----------------------------------------------------------------------------------------------------------------
    # STEP 1: Find all radius log file paths since latest sync
    # ----------------------------------------------------------------------------------------------------------------
    print("[*] Finding all radius log file paths...")
    dateFolderSince = latestRadiusLogInTracer.split("T")[0]
    logFilesPaths = []

    for dateFolder in os.listdir(pathOrigin):
        if dateFolder[0].isdigit():
            if dateFolder >= dateFolderSince:
                filesInFolder = os.listdir(pathOrigin + "/" + dateFolder)
                for filename in filesInFolder:
                    if filename.startswith('radius'):
                        logFilePath = pathOrigin + "/" + dateFolder + '/' + filename
                        logFilesPaths.append(logFilePath)

    logFilesPaths.sort()
    print(f"[*] Found {len(logFilesPaths)} radius log files to process")





    # ----------------------------------------------------------------------------------------------------------------
    # STEP 2: Read and parse radius log files
    # ----------------------------------------------------------------------------------------------------------------
    print("[*] Reading and parsing radius log files...")
    radiusLogins = []

    for logFilePath in logFilesPaths:
        if logFilePath.endswith('.gz'):
            with gzip.open(logFilePath, 'rt', encoding="utf-8") as radiusFile:
                logs = radiusFile.readlines()
        else:
            with open(logFilePath, 'rt', encoding="utf-8") as radiusFile:
                logs = radiusFile.readlines()
        
        for log in logs:
            logJson = json.loads(log)
            logJson['ts'] = int(str(logJson['ts']).split('.')[0])
            logJson['time'] = datetime.fromtimestamp(logJson['ts'], pytz.timezone("Europe/Vilnius")).strftime('%Y-%m-%dT%H:%M:%S')
            logJson['unifiIP'] = logJson['id.orig_h']
            
            if 'username' in logJson:
                logJson['username'] = logJson['username'].lower()

            if latestRadiusLogInTracer <= logJson['time']:
                if 'username' in logJson and 'mac' in logJson:
                    chunk = {
                        "username": logJson['username'],
                        "mac": logJson['mac'],
                        "result": logJson['result'],
                        'unifiip': logJson['unifiIP'],
                        "time": logJson['time']
                    }
                    radiusLogins.append(chunk)

    sendJson['RadiusLogins'] = radiusLogins
    print(f"[*] Parsed {len(radiusLogins)} new radius login entries")





    # ----------------------------------------------------------------------------------------------------------------
    # STEP 3: Send data to Tracer
    # ----------------------------------------------------------------------------------------------------------------
    print("[*] Sending data to Tracer...")
    print("[*] Prepared " + "%.2f" % (len(json.dumps(sendJson)) / (1024 * 1024)) + " Megabytes to Tracer System.")

    response = requests.post(
        config['tracer']['tracerOnionBridgeUrl'],
        json=sendJson,
        headers={'X-API-Key': config['tracer']['tracerOnionBridgeApi']}
    )

    print("[*] Tracer response:")
    print(response.text)




if __name__ == "__main__":
    while True:
        sendDataToTracer()

        print("[*] Sleeping for 60 seconds...\n\n")
        time.sleep(60)