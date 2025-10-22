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
import datetime

# Assign spreadsheet filename to `file`
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))

with open(THIS_FOLDER+'/collaborations.dict', 'rb') as DictFile:
    Cdict = pickle.load(DictFile)

with open(THIS_FOLDER+'/allChannelsIndex.dict', 'rb') as DictFile:
    CIndex = pickle.load(DictFile)

# construct graph
from igraph import *

full = defaultdict()
group1 = defaultdict()
group2 = defaultdict()
group3 = defaultdict ()
valgroup = defaultdict()
separatingDay1 = datetime.date(2017,1,28)
separatingDay2 = datetime.date(2017,2,28)
beforeVertexSet = set()
laterVertexSet = set()

# extract 
for vid,info in Cdict.items():
    date = info['publishedAt'] # just a string in form of YYYY-MM-DD
    date_time_obj = datetime.datetime.strptime(date, '%Y-%m-%d')
    date = date_time_obj.date() # a datetime object
    edge = (CIndex[info['collabChannelId']],CIndex[info['selfChannelId']])
    full[vid]=edge

    if date<separatingDay1:
        group1[vid]=edge
    elif date<separatingDay2: 
        if edge not in group1.values():
            group2[vid]=edge
    elif edge not in group1.values():
        if edge not in group2.values():
            group3[vid]=edge
    
    if date<separatingDay2:
        valgroup[vid]=edge


def constructGraph(data, interval):
    # construct graph
    G=Graph() # undirected graph
    # add nodes
    G.add_vertices(len(CIndex))
    G.vs['name']=CIndex.values()
    # add eages
    edgeWeightDict = defaultdict()
    for vID, (c1,c2) in data.items():
      if (c1,c2) not in edgeWeightDict.keys():
        edgeWeightDict[(c1,c2)]=1 # initialize the weight as 1
      else:
        edgeWeightDict[(c1,c2)] = edgeWeightDict[(c1,c2)]+1

    G.add_edges(edgeWeightDict.keys())
    G.es['weight']= [float(w) for w in edgeWeightDict.values()]
    # add attribute to edges 
    G.es['interval']=interval
    summary(G)
    return G

subG1 = constructGraph(group1,1)
subG2 = constructGraph(group2,2)
subG3 = constructGraph(group3,3)
fullG = constructGraph(full,0)
valG = constructGraph(valgroup,0)

#g.save("youtubeCollaboration.net")
#print(max(g.vs.degree()))

def plotG(g):
  #plot whole network
  layout = g.layout("rt_circular")
  color_dict = {1:"gray", 2:"purple",3:"green",0:"gray"}
  edge_color = [color_dict[i] for i in g.es["interval"]]

  plot(g, layout=layout, vertex_size=5,edge_color=edge_color,vertex_color='blue')

plotG(subG1)