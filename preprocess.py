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
fileV = THIS_FOLDER+'/youtube_videoSnippet.xlsx'
fileC = THIS_FOLDER+'/df_filtered_collabs.xlsx'

# Load spreadsheet
xl = pd.ExcelFile(fileV)

# Load a sheet into a DataFrame by name: df
dfV = xl.parse('youtube_videoSnippet')

# Load spreadsheet
xl = pd.ExcelFile(fileC)

# Load a sheet into a DataFrame by name: df
dfC = xl.parse('Sheet1')

# Get the video id list
videos = defaultdict()

# Get the Channel id list
channels = defaultdict()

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

collaborations = defaultdict()   
for line in dfC.values:
  if not isNaN(line[2]):
    collabChannelId = line[2].strip()
  if not isNaN(line[8]):
    selfChannelId = line[8].strip()
  if not isNaN(line[6]):
    collabChannelPopularity = int(line[6])
  if not isNaN(line[12]):
    selfChannelPopularity = int(line[12]) 
  if not isNaN(line[14]):
    videolist = json.loads(line[14])
    for video in videolist:
      collaborations[video]={"collabChannelId":collabChannelId, "selfChannelId":selfChannelId,"collabChannelPopularity":collabChannelPopularity,"selfChannelPopularity":selfChannelPopularity }

with open(THIS_FOLDER+'/original_collaborations.dict', 'wb') as outputFile:
    pickle.dump(collaborations, outputFile)
print("Total count of origianl collaborations:",len(collaborations))

failCount =0
for line in dfV.values:
    # when videos column is not NaN
    if not isNaN(line[0]):
      vID=line[0].strip()
      if not isNaN(line[1]):
        if line[1]=="[]":
          failCount +=1
          continue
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
            continue
          channelID = info['channelID']
          date = info['date']
        
        videos[vID]={"channelID":channelID,"date":date}

print("total videos: ", len(dfV))
print("fail count:",failCount)
with open('collaboration_videos.dict', 'wb') as outputFile:
    pickle.dump(videos, outputFile)

####### prepare query######
import datetime
for vID,info in videos.items():
  date_time_obj = datetime.datetime.strptime(info['date'], '%Y-%m-%d')
  date = date_time_obj.date()
  after = date - datetime.timedelta(60)
  afterString = after.strftime("%Y-%m-%d")
  try:
    collaborations[vID]['publishedAt'] = info['date']
    collaborations[vID]['60daysAgo'] = afterString
  except:
    #print("no such video :",vID)
    continue

###########################################################################
import csv  
with open(THIS_FOLDER+'/collaborations.csv', 'w', encoding="utf-8-sig", newline='') as csvfile:
    fieldnames =['videoID','collabChannelId','collabChannelPopularity','selfChannelId','selfChannelPopularity','publishedAt','60daysAgo']
    dictwriter = csv.DictWriter(csvfile,fieldnames)
    dictwriter.writeheader()
    removed = []
    for vID, info in collaborations.items():
      try:
        dictwriter.writerow({'videoID':vID,'collabChannelId':info['collabChannelId'],
                           'collabChannelPopularity':info['collabChannelPopularity'],
                           'selfChannelId':info['selfChannelId'],
                           'selfChannelPopularity':info['selfChannelPopularity'],
                           'publishedAt':info['publishedAt'],'60daysAgo':info['60daysAgo']})
      except:
        #print("No date for video:",vID)
        #print("Remove it from collaborations")
        removed.append(vID)

# removed the entries that has no info for the video
print("removed count:",len(removed))
for vID in removed:
  del collaborations[vID]

with open(THIS_FOLDER+'/collaborations.dict', 'wb') as outputFile:
    pickle.dump(collaborations, outputFile)
print("Total count of filtered collaborations:",len(collaborations))


#### channelID and Index look up dictionary
allChannels = defaultdict()

for vID, info in collaborations.items():
  if info['collabChannelId'] not in allChannels.keys():
    allChannels[info['collabChannelId']]=len(allChannels)
  if info['selfChannelId'] not in allChannels.keys():
    allChannels[info['selfChannelId']]=len(allChannels)

print(len(allChannels))
with open(THIS_FOLDER+'/allChannelsIndex.dict', 'wb') as outputFile:
    pickle.dump(allChannels, outputFile)