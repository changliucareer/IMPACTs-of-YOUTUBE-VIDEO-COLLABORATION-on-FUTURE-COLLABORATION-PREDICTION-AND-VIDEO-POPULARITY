# IDS595 project 
# Author: Chang Liu
# Date: April 2021
##################################################################
import os
# load collaboration xlsx file
import pandas as pd
from collections import defaultdict
import json
import pickle

# Assign spreadsheet filename to `file`
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))
file = THIS_FOLDER+'/youtube_videoSnippet.xlsx'

# Load spreadsheet
xl = pd.ExcelFile(file)

# Load a sheet into a DataFrame by name: df1
df = xl.parse('youtube_videoSnippet')

# Get the video id list
videos = defaultdict()

def isNaN(string):
    return string != string

def toJson(s):
  s = s.replace('"','$$$')
  s = s.replace("\'", "\"")
  s = s.replace('$$$',"'")
  s = s.replace('\t','')
  s = s.replace('\n','')
  s = s.replace('\r', '')
  s = s.replace(',}','}')
  s = s.replace(',]',']')
  # remove all non-ascii charactor
  encoded_s = s.encode("ascii", "ignore")
  decode_s = encoded_s.decode()
  return decode_s

def myjsonload(s):
  s = s.strip("[{")
  s = s.strip("}]")
  slist = s.split(',')
  date =''
  channelID=''
  for each in slist:
    eachlist = each.split(":")
    for i,ss in enumerate(eachlist):
      if "publishedAt" in ss:
        temp = eachlist[i+1].strip()
        date = temp.strip('"')[:10]
        break
      elif "channelId" in ss:
        temp = eachlist[i+1].strip()
        channelID = temp.strip('"')
        break
    if date!='' and channelID!='':
      return {'channelID':channelID,'date':date}
  
  print("fail to parse:",s)
  return None
    


failCount =0
for line in df.values:
    # when videos column is not NaN
    if not isNaN(line[0]):
      vID=line[0].strip()
      if not isNaN(line[1]):
        if line[1]=="[]":
          failCount +=1
          break
        # in order to read with json, process the string
        line[1] = toJson(line[1])
        try:
          infolist = json.loads(line[1])
          channelID = infolist[0]['snippet']['channelId']
          date = infolist[0]['snippet']['publishedAt'][:10]
        except:
          info = myjsonload(line[1])
          if info==None:
            failCount +=1
            break
          channelID = info['channelID']
          date = info['date']
        
        videos[vID]={"channelID":channelID,"date":date}

print("total videos: ", len(df))
print("fail count:",failCount)

####### prepare query######
import datetime
for vID,info in videos.items():
  date_time_obj = datetime.datetime.strptime(info['date'], '%Y-%m-%d')
  date = date_time_obj.date()
  start = date - datetime.timedelta(30)
  end = date + datetime.timedelta(30)
  startString = start.strftime("%Y-%m-%d")
  endString = end.strftime("%Y-%m-%d")
  videos[vID]['startDate'] = startString
  videos[vID]['endDate'] = endString

with open('collaboration_videos.dict', 'wb') as outputFile:
    pickle.dump(videos, outputFile)

def writeIntoLog(text,filename):
    with open(filename, "a") as file: 
        # Writing log to a file 
        file.write(text+'\n')
###########################################################################
# -*- coding: utf-8 -*-
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ['https://www.googleapis.com/auth/yt-analytics.readonly']

API_SERVICE_NAME = 'youtubeAnalytics'
API_VERSION = 'v2'
CLIENT_SECRETS_FILE = 'client_secret_1081164563525-q457410kv78jv83esl7feralb9ag670h.apps.googleusercontent.com.json'
def get_service():
  flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
  credentials = flow.run_console()
  return build(API_SERVICE_NAME, API_VERSION, credentials = credentials)

def execute_api_request(client_library_function, **kwargs):
  response = client_library_function(
    **kwargs
  ).execute()

  return response

if __name__ == '__main__':
  # Disable OAuthlib's HTTPs verification when running locally.
  # *DO NOT* leave this option enabled when running in production.
  os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

  youtubeAnalytics = get_service()

  responseDict = defaultdict()
  for vID, info in videos.items():
    CHANNEL_ID = info['channelID']
    startDate = info['startDate']
    endDate = info['endDate']

    response = execute_api_request(
      youtubeAnalytics.reports().query,
      ids='channel=='+CHANNEL_ID,
      startDate = startDate,
      endDate = endDate,
      metrics='views,likes,dislikes',
      dimensions='day,video'
    )
    writeIntoLog(str(response),'response.txt')
    responseDict[vID] = response['items']