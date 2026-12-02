import pandas as pd
import numpy as np
from scipy.cluster.vq import kmeans2, vq
import os
from csv_converter import export_csv
from matplotlib import pyplot as plt
SYSTEM = '1_7'


old_distances = {'1_1':2.9,'1_2':2.7,'1_5':3.5,'1_6':2.7,'1_7':2.7}
floors = {'1_1':3,'1_2':7,'1_5':5,'1_6':4,'1_7':3}  #liczba kondygnacji razem z parterem

#1. Opening the CSV files
csv_path = "csv"
csv_files_list = os.listdir(csv_path)


file = f'SBB_System_{SYSTEM}_LT_table.csv'
system = SYSTEM
print(f'SYSTEM: {system}')
FLOOR_DIST_OLD = old_distances[system]
N_FLOORS = floors[system]
k = 2*(N_FLOORS-1)

df = pd.read_csv(f"{csv_path}/{file}",sep = ',')
df = df['dist (m)']


#training/evaluation data split
train_len = int(0.2*len(df))
test_len = len(df)-train_len
df_train = df.sample(train_len)
df_test = df.sample(test_len)



centroids = []
labels = []
floor_distances_corr=[]
correction_factor = 0
FLOOR_DIST_NEW = FLOOR_DIST_OLD
#reasonable initialization of the centroids:
for i in range(10):
    df_train_randomized = df_train.sample(int(0.8*len(df_train)))

    initial_centroids = np.array([-i*FLOOR_DIST_NEW for i in range(1,N_FLOORS)])
    initial_centroids = np.concatenate((initial_centroids,-initial_centroids))


    centroids,_ = kmeans2(df_train_randomized, initial_centroids, minit='matrix')
    centroids.sort()

    floor_distances_corr = [centroids[i]-centroids[i-1] for i in range(1,len(centroids))]
    q = int(np.floor(len(floor_distances_corr)/2))
    floor_distances_corr[q] = floor_distances_corr[q]/2

    FLOOR_DIST_NEW = np.mean(floor_distances_corr)
    correction_factor = FLOOR_DIST_OLD/FLOOR_DIST_NEW





#OTHER METHOD: floors uniformy spaced
uniform_trip_lengths = np.array([-i*FLOOR_DIST_NEW for i in range(1,N_FLOORS)])
uniform_trip_lengths = np.concatenate((uniform_trip_lengths,-uniform_trip_lengths))
uniform_trip_lengths.sort()

interpolations = (centroids+uniform_trip_lengths)/2


#LABELING THE DATA
labels, _ = vq(df, interpolations)
custom_labels = {}
floors_list = []

for i in range(k):
    if i<k/2:
        custom_labels[i] = int(i-k/2)
        floors_list.append(int(i-k/2))
    else:
        custom_labels[i] = int(i-k/2+1)
        floors_list.append(int(i-k/2+1))
labels = [custom_labels[label] for label in labels]



distances_corr =  df/correction_factor

if correction_factor<1:
    floors_corr_algo = np.array(distances_corr/(FLOOR_DIST_NEW+1)).round(2)
else:
    floors_corr_algo = np.array(distances_corr/FLOOR_DIST_OLD).round()


count = 0
for i in range(len(df)):
    if abs(round(floors_corr_algo[i])-labels[i])<=0.5:
        count+=1
concordance = count/len(df)*100

df_final = pd.DataFrame()
df_final['distance'] = df
df_final['floors_corr (clustering)'] = list(labels)
df_final['floors_corr (algorithm)'] = list(floors_corr_algo)


#PRINTOUTS
print(f'types of trips found by k-means algorithm (m): {centroids}')
print(f'distances between floors: {floor_distances_corr}')
print(f'New avg distance between floors: {FLOOR_DIST_NEW}')
print(f"corr. factor: {correction_factor}")
print(f"Concordance of clustering and algorithm classification: {round(concordance,3)}%")


#PLOTS
n = len(df)
x_start = 0
x_end =1
x = np.linspace(x_start,x_end,n)
fig = plt.figure()
ax = fig.add_subplot(111)
ax.grid()
ax.scatter(x,df)
ax.hlines(uniform_trip_lengths,x_start,x_end,color='red',label='uniformly spaced floors')
ax.hlines(centroids,x_start,x_end,color='orange',label='clustering result')
ax.hlines(interpolations,x_start-0.1,x_end+0.1,color='red',linestyle='--',lw=0.7,label='interpolation between both methods')
ax.set_ylabel("distance measured")
ax.set_title(f'System {system}')
ax.legend()
plt.show()

# fig2 = plt.figure()
# ax2 = fig2.add_subplot(111)
# ax2.hist(labels,bins=k)
plt.show()

