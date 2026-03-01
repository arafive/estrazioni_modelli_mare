
import os
import numpy as np
import matplotlib.pyplot as plt

from scipy.io import FortranFile
from itertools import permutations

lista_possibili_cartelle_lavoro = [
    '/media/daniele/Daniele2TB/test/estrazioni_modelli_mare',
    '/run/media/daniele.carnevale/Daniele2TB/test/estrazioni_modelli_mare'
]

cartella_lavoro = [x for x in lista_possibili_cartelle_lavoro if os.path.exists(x)][0]
os.chdir(cartella_lavoro)
del (lista_possibili_cartelle_lavoro, cartella_lavoro)

lista_possibili_cartelle_modelli = [
    '/media/daniele/Daniele2TB/varie/piccolo_ARC_STORICO',
    '/mnt/ARC_STORICO'
]

cartella_modelli = [x for x in lista_possibili_cartelle_modelli if os.path.exists(x)][0]
del (lista_possibili_cartelle_modelli)

# %%

percorso_dat = f'{cartella_modelli}/WW3/2024/12/01/ww3lig_2024120100.dat'
dimensione_file = os.path.getsize(percorso_dat)

shape = (25, 11, 112, 153)
combinazioni = list(permutations(shape))
shape = combinazioni[0]

record_size = np.prod(shape) * np.float32().nbytes

# Lettura del file
dtype = np.float32
block_size = np.prod(shape[1:]) * dtype().nbytes  # Dimensione di ciascun blocco

# data = np.empty(shape, dtype=dtype)
# with open(percorso_dat, 'rb') as f:
#     for i in range(shape[0]):
#         f.seek(4, 1)  # Salta il padding iniziale del blocco
#         data[i] = np.fromfile(f, dtype=dtype, count=np.prod(shape[1:])).reshape(shape[1:])
#         f.seek(4, 1)  # Salta il padding finale del blocco



with open(percorso_dat, 'rb') as f:
    data = np.fromfile(f, dtype=dtype, count=np.prod(shape))
data = data.reshape(shape, order='A')




print(data.shape)

# [4 byte padding] [Dati] [4 byte padding] [4 byte padding] [Dati] [4 byte padding] ...

# ind_t = shape.index(25)
# ind_v = shape.index(11)
# ind_lat = shape.index(112)
# ind_lon = shape.index(153)
# print(ind_t, ind_v, ind_lat, ind_lon)

for i in range(11):
    plt.imshow(data[1, i, ...])
    plt.show()
    plt.close()


















# %%
file_dat = np.fromfile(percorso_dat, dtype=np.float32)

### Davide: per questi .dat non va considerata la dimensione esatta del file perché sono fatti con il Fortran che ha un "bordo" inutile
dimensione = os.path.getsize(percorso_dat)
prodotto = np.prod(shape) * 4
print(dimensione)
print(np.prod(shape))
print(len(file_dat))
# # assert dimensione == prodotto, f'La shape non va bene. {dimensione:_d} != {prodotto:_d}'

### Vedi chat: https://chatgpt.com/c/67e6bac2-1d30-8005-a01a-119df17797f6

### Non sono riuscito a farli :(
# np_dat = np.reshape(file_dat, shape, order='F')

# with FortranFile(percorso_dat, 'r') as f:
#     np_dat = f.read_reals(np.float32).reshape(shape)

# with open(percorso_dat, 'rb') as f:
#     file_content = f.read()

# # Rimuove i primi e/o ultimi N byte se sono padding
# padding_size = 4  # Cambia se necessario
# file_dat2 = np.frombuffer(file_content[padding_size:-padding_size], dtype=np.float32)

# np_dat = file_dat.reshape(shape)


# with FortranFile(percorso_dat, 'r') as f:
#     data = []
#     try:
#         while True:
#             data.append(f.read_reals(np.float32))
#     except EOFError:
#         pass  # Fine del file raggiunta

# file_dat = np.concatenate(data)

# # Taglia i dati extra e riformatta
# file_dat = file_dat[:np.prod(shape)].reshape(shape)

file_dat = np.fromfile(percorso_dat, dtype=np.float32)

# Taglio degli elementi extra e reshape
np_dat = file_dat[:np.prod(shape)].reshape(shape)


# %%
plt.imshow(np.rot90(np_dat[20, 4, :, :], k=3).T)
plt.show()
plt.close()

print('\n\nDone')
