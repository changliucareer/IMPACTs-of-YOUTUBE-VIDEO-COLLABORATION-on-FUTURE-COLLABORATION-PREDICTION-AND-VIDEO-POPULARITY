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
import networkx as nx
import csv

# Assign spreadsheet filename to `file`
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))

# read the graph

subG1 = nx.read_gml(THIS_FOLDER+'/FilteredSubGraph1_gml')
subG2 = nx.read_gml(THIS_FOLDER+'/FilteredSubGraph2_gml')
subG3 = nx.read_gml(THIS_FOLDER+'/FilteredSubGraph3_gml')
fullG = nx.read_gml(THIS_FOLDER+'/FilteredFullGraph_gml')


trainG = nx.read_gml(THIS_FOLDER+'/FilteredTrainGraph_gml')
valG = nx.read_gml(THIS_FOLDER+'/FilteredValidationGraph_gml')
testG = nx.read_gml(THIS_FOLDER+'/FilteredTestGraph_gml')

print(nx.info(fullG))

# get similarity measurements
def getSimilarities(G):

    # get positive edges feature scores
    #positive edges
    pos_edges = G.edges()
    pJC=[]
    pRA=[]
    pCN=[]
    pAA=[]
    pPA=[]
    for e in pos_edges:
      preds = nx.jaccard_coefficient(G, [e])
      for u, v, p in preds:
        pJC.append(p)
      preds = nx.resource_allocation_index(G, [e])
      for u, v, p in preds:
        pRA.append(p)
      preds = nx.cn_soundarajan_hopcroft(G, [e])
      for u, v, p in preds:
        pCN.append(p)
      preds = nx.adamic_adar_index(G, [e])
      for u, v, p in preds:
        pAA.append(p)
      preds = nx.preferential_attachment(G, [e])
      for u, v, p in preds:
        pPA.append(p)
    pos_scores={'posEdges':pos_edges,'JC':pJC,'RA':pRA,'CN':pCN,'AA':pAA,'PA':pPA}

    # get negative edges feature scores
    # Jaccard Coefficient
    JC = list(nx.jaccard_coefficient(G))
    nJC = [score for (n1,n2,score) in JC]
    # Resource Allocation Index
    RA = list(nx.resource_allocation_index(G))
    nRA = [score for (n1,n2,score) in RA]
    # Community Common Neighbor
    CN = list(nx.cn_soundarajan_hopcroft(G))
    nCN= [score for (n1,n2,score) in CN]
    # Adamic Adar Index
    AA = list(nx.adamic_adar_index(G))
    nAA = [score for (n1,n2,score) in AA]
    # Preferential Attachment
    PA = list(nx.preferential_attachment(G))
    nPA = [score for (n1,n2,score) in PA]

    nonObservedEdges = [(n1,n2) for (n1,n2,score) in JC]
    neg_scores={'negEdges':nonObservedEdges,'JC':nJC,'RA':nRA,'CN':nCN,'AA':nAA,'PA':nPA}
    
    return pos_scores, neg_scores
"""
sub1_posScores,sub1_negScores = getSimilarities(subG1)
sub2_posScores,sub2_negScores = getSimilarities(subG2)
sub3_posScores,sub3_negScores = getSimilarities(subG3)
"""

train_posScores,train_negScores = getSimilarities(trainG)
val_posScores,val_negScores = getSimilarities(valG)
test_posScores,test_negScores = getSimilarities(testG)


def write_to_csv(pos_scores,neg_scores,filename):
    with open(filename,"w",newline="") as csvfile:
        writer=csv.writer(csvfile)
        writer.writerow(["edge","JC","RA","CN","AA","PA","Label"])
        for i,edge in enumerate(pos_scores['posEdges']):
          writer.writerow([edge,pos_scores['JC'][i],pos_scores['RA'][i],pos_scores['CN'][i],
                            pos_scores['AA'][i],pos_scores['PA'][i],1])
        for i,edge in enumerate(neg_scores['negEdges']):
          writer.writerow([edge,neg_scores['JC'][i],neg_scores['RA'][i],neg_scores['CN'][i],
                            neg_scores['AA'][i],neg_scores['PA'][i],0])

"""         
write_to_csv(sub1_posScores,sub1_negScores,THIS_FOLDER+'/sub1data.csv')
write_to_csv(sub2_posScores,sub2_negScores,THIS_FOLDER+'/sub2data.csv')
write_to_csv(sub3_posScores,sub3_negScores,THIS_FOLDER+'/sub3data.csv')
"""


write_to_csv(train_posScores,train_negScores,THIS_FOLDER+'/traindata.csv')
write_to_csv(val_posScores,val_negScores,THIS_FOLDER+'/valdata.csv')
write_to_csv(test_posScores,test_negScores,THIS_FOLDER+'/testdata.csv')



"""
# similarity-based algorithm to predict furture link
def predict(scores,threshold):
  #sort by the score
  preds= sorted(scores,key=lambda s:s[2])
  preds = [tp for tp in preds if tp[2]>threshold]

  return preds


# evaluation
def accuracy(preds,testG):
  correct=0
  for (c1,c2,s) in preds:
    if (c1,c2) in testG.edges():
      correct +=1
  return correct/len(preds)

try:
  JC_preds = predict(trainScores['JC'],0.9)
  JC_accuracy = accuracy(JC_preds,testG)
  print("JC_accuracy:",JC_accuracy)
except:
  print("E")
try:
  RA_preds = predict(trainScores['RA'],0.9)
  RA_accuracy = accuracy(RA_preds,testG)
  print("RA_accuracy:",RA_accuracy)
except:
  print("E")
try:
  CN_preds = predict(trainScores['CN'],0.9)
  CN_accuracy = accuracy(CN_preds,testG)
  print("CN_accuracy:",CN_accuracy)
except:
  print("E")
try:
  AA_preds = predict(trainScores['AA'],0.9)
  AA_accuracy = accuracy(AA_preds,testG)
  print("AA_accuracy:",AA_accuracy)
except:
  print("E")
try:
  PA_preds = predict(trainScores['PA'],0.9)
  PA_accuracy = accuracy(PA_preds,testG)
  print("PA_accuracy:",PA_accuracy)
except:
  print("E")

"""






