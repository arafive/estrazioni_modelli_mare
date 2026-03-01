
import os
import pickle
import cfgrib

import numpy as np
import pandas as pd
import xarray as xr

import matplotlib.pyplot as plt

def f_log_ciclo_for(lista_di_liste):
    """Log per un ciclo for."""
    # lista_di_liste. Ogni lista contiene 3 elementi:
    # Il primo è la descrizione, il secondo è l'elemento di ogni ciclo, il terzo è la lista iterata.

    str_output = ''
    for n, i in enumerate(lista_di_liste, 1):
        assert len(i) == 3, 'Ci sono meno di 3 elementi. Modifica.'
        
        if not type(i[2]) == list:
            i[2] = list(i[2])
            
        sub_str = f'{i[0]}{i[1]} [{i[2].index(i[1]) + 1}/{len(i[2])}]'
        str_output = str_output + sub_str
        if not n == len(lista_di_liste):
            str_output = str_output + ' · '

    print(str_output)
    
####################
####################

lista_possibili_cartelle_lavoro = [
    '/media/daniele/Daniele2TB/test/estrazioni_modelli_mare',
    '/run/media/daniele.carnevale/Daniele2TB/test/estrazioni_modelli_mare'
]

cartella_lavoro = [x for x in lista_possibili_cartelle_lavoro if os.path.exists(x)][0]
os.chdir(cartella_lavoro)
del (lista_possibili_cartelle_lavoro, cartella_lavoro)

lista_possibili_cartelle_modelli = [
    '/mnt/ARC_STORICO',
    '/media/daniele/Daniele2TB/varie/piccolo_ARC_STORICO'
]

cartella_modelli = [x for x in lista_possibili_cartelle_modelli if os.path.exists(x)][0]
del (lista_possibili_cartelle_modelli)

####################
####################

cartella_output = './output'
os.makedirs(cartella_output, exist_ok=True)

lista_date = pd.date_range('2025-01-01', '2025-01-03', freq='1D')

variabile = 'swh'

dict_modelli = {
    'WW3': {
        'ww3ita': {'start': ['00', '12']},
        'ww3MED': {'start': ['00', '12']},
        'ww3mita': {'start': ['00']},
        'ww3mMED': {'start': ['00']}
        },
    'ECMWF': {
        'ecwam': {'start': ['00', '12']}
        }
    }

dict_punti = {
    'BOACM': {'lat': 43.92, 'lon': 8.17}
    }

os.system('rm /tmp/*.idx')

# %%

for stazione in dict_punti.keys():
    
    for cartella in dict_modelli.keys():

        for modello in dict_modelli[cartella].keys():

            for start in dict_modelli[cartella][modello]['start']:
                dict_df = {}

                for d in lista_date:
                    f_log_ciclo_for([
                        ['Stazione ', stazione, list(dict_punti.keys())],
                        ['Cartella ', cartella, list(dict_modelli.keys())],
                        ['Modello ', modello, list(dict_modelli[cartella].keys())],
                        ['Start ', start, list(dict_modelli[cartella][modello]['start'])],
                        ['Data ', d, lista_date],
                        ])

                    cartella_run = f'{cartella_modelli}/{cartella}/{d.year}/{d.month:02d}/{d.day:02d}'

                    if cartella == 'WW3':
                        nome_grib = f'{modello}_{d.year}{d.month:02d}{d.day:02d}{start}.grb'
                        ds = xr.open_dataset(f'{cartella_run}/{nome_grib}', engine='cfgrib', backend_kwargs={'indexpath': f'/tmp/{nome_grib}.idx'})
                        ds = ds.sortby('latitude', ascending=False)
                    
                    elif cartella == 'ECMWF':
                        nome_grib = f'ecmf_0.1_{d.year}{d.month:02d}{d.day:02d}{start}_431x161_-6_37_30_46_undef_0.grb'
                        ds = cfgrib.open_datasets(f'{cartella_run}/{nome_grib}', backend_kwargs={'indexpath': f'/tmp/{nome_grib}.idx'})[0]
                    
                    # print(float(ds.latitude.values[0]), float(ds.latitude.values[-1]))
                    # print(float(ds.longitude.values[0]), float(ds.longitude.values[-1]))
    
                    # a = ds['swh'].values[1]
                    # plt.imshow(a)
                    # plt.title(f'{modello} {start}')
                    # plt.show()
                    # plt.close()
    
                    df = pd.DataFrame(
                        ds[variabile].sel(longitude=dict_punti[stazione]['lon'], latitude=dict_punti[stazione]['lat'], method='nearest'),
                        columns=[variabile],
                        index=pd.to_datetime(ds['valid_time'].values)
                        )
    
                    ### Check per i modello a grana grossa
                    ### Commento tutto perché i MED non li usano, anche se sarebbe interessante farlo come suggerisce Davide
                    
                    ### Capita ad esempio con la boa di Capo Mele che essendo molto vicina alla costa
                    ### la selezione del punto del modello più vicino cada sulla "terra" e l'estrazione sia tutta
                    ### fatta da NaN. In questo caso devo cercare nei dintorni.
                    
                    # if df.shape[0] != df.dropna().shape[0]:
                    #     ### Prendo dei punti intorno al più vicino allargando la griglia di un dx finché
                    #     ### non trovo almeno un punto valido. Se ne trovo più di uno faccio la media.
    
                    #     ### Prendo la grana del modello
                    #     d_lat = float(((ds.latitude.values[0] - ds.latitude.values[-1]) / ds.latitude.values.shape)[0].round(3))
                    #     d_lon = float(((ds.longitude.values[-1] - ds.longitude.values[0]) / ds.longitude.values.shape)[0].round(3))
                        
                    #     ### Bisogna percorre con un while una sorta di spirale
                    #     while df.shape[0] != df.dropna().shape[0]:
                        
                    #         stop
                    
                    ### TODO leggi anche i modelli lig che sono in formato .dat
                    
                    dict_df[d] = df
                    
                pickle.dump(dict_df, open(f'{cartella_output}/dict_{stazione}_{modello}_{start}.pkl', 'wb'))
                print()

# %% Controllo con i dati osservati

if os.uname().nodename == '01588-lenovo.cfmi.arpal.org':
    
    import cx_Oracle
    dsnStr = cx_Oracle.makedsn('cfmi_db.regione.liguria.it', '1522', 'cfmi')
    connessione = cx_Oracle.connect(user='cmi', password='cmi', dsn=dsnStr)
    
    tempo_inizio = lista_date[0].strftime(format='%Y%m%d%H%M') # UTC
    tempo_fine   = (lista_date[-1] + pd.DateOffset(hours=144)).strftime(format='%Y%m%d%H%M') # UTC
    
    query = f"""
    select
    to_char(data.dtrf, 'YYYY-MM-DD HH24:MI:SS') as TEMPO,
    data.WAVHM/10 as ALTEZZA_ONDA_SIGNIFICATIVA,
    data.WAVHX/10 as ALTEZZA_ONDA_MASSIMA,
    data.WAVDP as DIREZ_ONDA_PREVALENTE,
    data.WAVPM/10 as PERIODO
      
    from data
    where code='BOACM'
    and data.dtrf between to_date('{tempo_inizio}', 'YYYYMMDDHH24MI') and to_date('{tempo_fine}', 'YYYYMMDDHH24MI')
    """
    
    df_query = pd.read_sql(query, con=connessione)
    
    df_query['TEMPO'] = pd.to_datetime(df_query['TEMPO'])
    df_query = df_query.set_index('TEMPO')
    df_query.index.name = ''
    
    df_query = df_query.reindex(pd.date_range(tempo_inizio, tempo_fine, freq='3h'))
    
    ####################
    ####################
    
    for stazione in dict_punti.keys():
        lista_dizionari = sorted([x for x in os.listdir(cartella_output) if stazione in x])
        
        dict_previsioni = {}
        
        for l in lista_dizionari:
            dict_previsioni[l] = pickle.load(open(f'{cartella_output}/{l}', 'rb'))
        
        for d in lista_date:
            
            df_tot = pd.DataFrame()
            for l in lista_dizionari:
                prev = dict_previsioni[l][d]
                prev.columns = [l.split('_', 2)[-1].split('.')[0]]
                df_tot = pd.concat([df_tot, prev], axis=1)
                
            obs = df_query.loc[df_tot.index]['ALTEZZA_ONDA_SIGNIFICATIVA']
            obs.name = 'obs'
            
            df_tot = pd.concat([df_tot, obs], axis=1)
            df_tot = df_tot.fillna(value=np.nan)
            df_tot = df_tot.infer_objects()
            
            df_tot.plot()
            plt.title(str(d))
            plt.legend(prop={'size': 6}, ncol=2, loc='upper left')
            plt.show()
            plt.close()

print('\n\nDone')