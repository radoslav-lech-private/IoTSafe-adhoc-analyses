import numpy as np
from matplotlib import pyplot as plt

x=np.linspace(-8,8)

def sigmoid(x,n_floors=7):
    n = n_floors-1
    return 2*n/(1+np.exp(-1/3*x))-n

fig = plt.figure()
plt.plot(x,sigmoid(x))
plt.grid()
plt.show()

