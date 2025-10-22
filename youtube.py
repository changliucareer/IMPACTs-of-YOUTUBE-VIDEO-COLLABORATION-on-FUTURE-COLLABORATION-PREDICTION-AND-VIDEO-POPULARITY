from googleapiclient.discovery import build

#api_key = "AIzaSyBcSy3Qew2L2jhBdx3mS0fUWbbpCF4ML-U"
api_key = "AIzaSyANR9y1WTiDazTWRJsY1voec9d6qbxv25c"

youtube = build('youtube','v3', developerKey=api_key)

import json
import pickle
import datetime
import time
import re
import copy
import numpy
from collections import defaultdict
import csv  
from pprint import pprint
import os

# Assign spreadsheet filename to `file`
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))


def isNaN(string):
    return string != string
'''
# Get the video id list
videosIDlist = []
for line in df.values:
    # when videos column is not NaN
    if not isNaN(line[14]):
        linelist = json.loads(line[14])
        videosIDlist.extend(linelist)
'''
with open(THIS_FOLDER+'/collaborations.dict', 'rb') as DictFile:
    Vdict = pickle.load(DictFile)


import csv  
with open('youtube_videoSnippet.csv', 'w', encoding="utf-8-sig", newline='') as csvfile:
    fieldnames =['videoID','snippet']
    dictwriter = csv.DictWriter(csvfile,fieldnames)
    dictwriter.writeheader()

    videosDict = defaultdict()

    for vid in Vdict.keys():
        print("request for video: ",vid)
        try:
            request = youtube.videos().list(part='snippet',id=vid)
            response = request.execute()
            videosDict[vid]=response['items']
            dictwriter.writerow({'videoID':vid,'snippet': response['items']}) 
        except Exception as e:
            print(e)
            
# save the dict
with open(THIS_FOLDER+'/youtube_videoSnippet.dict', 'wb') as outputFile:       
    pickle.dump(videosDict, outputFile)