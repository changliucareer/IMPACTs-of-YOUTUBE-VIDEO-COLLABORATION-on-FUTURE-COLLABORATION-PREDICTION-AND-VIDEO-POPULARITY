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
import datetime
import networkx as nx

# Assign spreadsheet filename to `file`
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))


with open(THIS_FOLDER+'/collaborations.dict', 'rb') as DictFile:
    Cdict = pickle.load(DictFile)

with open(THIS_FOLDER+'/allChannelsIndex.dict', 'rb') as DictFile:
    CIndex = pickle.load(DictFile)

#full = defaultdict()
group1 = defaultdict()
group2 = defaultdict()
group3 = defaultdict ()
separatingDay1 = datetime.date(2017,1,28)
separatingDay2 = datetime.date(2017,2,28)
beforeVertexSet = set()
laterVertexSet = set()

#group3sub1 = defaultdict()
#group3sub2 = defaultdict()
#group3sub3 = defaultdict()

# extract 
for vid,info in Cdict.items():
    date = info['publishedAt'] # just a string in form of YYYY-MM-DD
    date_time_obj = datetime.datetime.strptime(date, '%Y-%m-%d')
    date = date_time_obj.date() # a datetime object
    edge = (CIndex[info['collabChannelId']],CIndex[info['selfChannelId']])

    if date<separatingDay1:
        group1[vid]=edge
    if date<separatingDay2: 
        group2[vid]=edge
    group3[vid]=edge
"""
    full[vid]=edge

    if date<separatingDay1:
        group1[vid]=edge
    elif date<separatingDay2: 
        if edge not in group1.values():
            group2[vid]=edge
    elif edge not in group1.values():
        if edge not in group2.values():
            group3[vid]=edge
"""
    

def constructGraph(data, interval):
    # construct graph
    G=nx.Graph() # undirected graph
    # add nodes
    G.add_nodes_from(range(len(CIndex)))
    # add eages
    edgeWeightDict = defaultdict()
    for vID, (c1,c2) in data.items():
      if (c1,c2) not in edgeWeightDict.keys():
        edgeWeightDict[(c1,c2)]=1 # initialize the weight as 1
      else:
        edgeWeightDict[(c1,c2)] = edgeWeightDict[(c1,c2)]+1

    weighted_edges_tuples = [(c1,c2,weight) for (c1,c2),weight in edgeWeightDict.items()]
    G.add_weighted_edges_from(weighted_edges_tuples)
    # add attribute to edges 
    for e in G.edges():
        G.edges[e]['intervel']=interval
    # Adding community attribute
    for node in G.nodes():
        G.nodes[node]['community'] = 1

    return G
"""
subG1 = constructGraph(group1,1)
subG2 = constructGraph(group2,2)
subG3 = constructGraph(group3,3)
fullG = constructGraph(full,0)
"""
trainG = constructGraph(group1,1)
valG = constructGraph(group2,2)
testG = constructGraph(group3,3)

"""
print("final subG1 #edges:",len(subG1.edges()))
print("final subG2 #edges:",len(subG2.edges()))
print("final subG3 #edges:",len(subG3.edges()))
print("final fullG #edges:",len(fullG.edges()))

# store the graph
nx.write_gml(subG1,THIS_FOLDER+'/FilteredSubGraph1_gml')
nx.write_gml(subG2,THIS_FOLDER+'/FilteredSubGraph2_gml')
nx.write_gml(subG3,THIS_FOLDER+'/FilteredSubGraph3_gml')
nx.write_gml(fullG,THIS_FOLDER+'/FilteredFullGraph_gml')
"""          
print("final trainG #edges:",len(trainG.edges()))
print("final validationG #edges:",len(valG.edges()))
print("final testG #edges:",len(testG.edges()))


# store the graph
nx.write_gml(trainG,THIS_FOLDER+'/FilteredTrainGraph_gml')
nx.write_gml(valG,THIS_FOLDER+'/FilteredValidationGraph_gml')
nx.write_gml(testG,THIS_FOLDER+'/FilteredTestGraph_gml')
