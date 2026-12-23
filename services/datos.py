import pandas as pd

def obtenerInformacionGeneral(inventario, catalogo, bloqueadas) :
    ubicacionesSinBloqueo = catalogo[
        ~catalogo["UbicacionID"].isin(bloqueadas["UbicacionID"])
    ]
    ubicacionesBloquedasCatalogo = catalogo[
        catalogo["UbicacionID"].isin(bloqueadas["UbicacionID"])
    ]
    ubicacionesDisponibles = ubicacionesSinBloqueo[
        ~ubicacionesSinBloqueo["UbicacionID"].isin(inventario["cellNo"])
    ]
    #Ubicaciones ocupadas
    ubicacionesOcupadas = catalogo[
        catalogo["UbicacionID"].isin(inventario["cellNo"])
    ]
    #Ubicaciones bloquedas con inventario
    ubicacionesOcupadasBloquedas = catalogo[
        catalogo["UbicacionID"].isin(bloqueadas["UbicacionID"]) &
        catalogo["UbicacionID"].isin(inventario["cellNo"])
    ]
    
    totalUbicaciones = len(ubicacionesDisponibles) + len(ubicacionesOcupadas) + len(ubicacionesBloquedasCatalogo)
    listaGeneral = [totalUbicaciones, len(ubicacionesDisponibles), len(ubicacionesOcupadas), len(ubicacionesBloquedasCatalogo)]
    
    return listaGeneral

def agregarEstadoCatalogo(catalogo, inventario, bloqueadas) :
    # Agregar nueva columna
    catalogo["Estado"] = "Vacia"
    # Agregamos los estados
    ubicacionesOcupadas = inventario.loc[
        inventario["Available stock/可用库存"] > 0,
        "cellNo"
    ]
    catalogo.loc[catalogo["UbicacionID"].isin(ubicacionesOcupadas), "Estado"] = "Ocupada"
    catalogo.loc[catalogo["UbicacionID"].isin(bloqueadas["UbicacionID"]), "Estado"] = "Bloqueada"
    
    return catalogo

def obtenerInformacionRack(idRack, inventario, catalogo):
    detalleRack = catalogo[
    catalogo["RackID"] == idRack
    ]
    
    inventarioRack = inventario[
    inventario["cellNo"].str.startswith(idRack + "-")
    ]
        
    inventarioRename = inventarioRack.rename(columns={'Total Stock/总库存': 'Total', 'Available stock/可用库存': 'Disponible', 'Locked Inventory/锁定库存': 'Bloqueado'})
    
    rackAgrupadoUbicaciones = inventarioRename.groupby('cellNo')[
        [
            'Total', 
            'Disponible', 
            'Bloqueado'
        ]
    ].sum()
    
    rackCompleto = detalleRack.merge(
        rackAgrupadoUbicaciones,
        left_on="UbicacionID",
        right_on="cellNo",
        how="left"
    )

    rackSinNulos = rackCompleto.fillna({
        'Total': 0,
        'Disponible': 0,
        'Bloqueado': 0
    })
    
    informacionRacks = rackSinNulos.to_dict('records')
    
    return informacionRacks

def ubicacionesVacias(catalogo, inventario, bloqueadas, pasillo):
    ubicacionesSinBloqueo = catalogo.loc[
        (~catalogo["UbicacionID"].isin(bloqueadas["UbicacionID"])) & (catalogo["Estado"] == "Vacia")
    ]
    if(pasillo == "all"):
        ubicacionesPasillo = catalogo.loc[
            (catalogo["Nivel"] != "A") & (catalogo["Altura Rack"] != "2"),
            ["UbicacionID"] 
        ]
    elif(pasillo == "NA"):
        ubicacionesPasillo = catalogo.loc[
            (catalogo["Nivel"] == "A") & (catalogo["Altura Rack"] != "2"),
            ["UbicacionID"] 
        ]
    elif(pasillo == "2m"):
        ubicacionesPasillo = catalogo.loc[
            catalogo["Altura Rack"] == 2,
            ["UbicacionID"] 
        ]
    else:
        ubicacionesPasillo = catalogo.loc[
            (catalogo["Pasillo"] == pasillo) & (catalogo["Nivel"] != "A") & (catalogo["Altura Rack"] != "2"),
            ["UbicacionID"] 
        ]

    ubicacionesVaciasWMS = pd.merge(
        ubicacionesSinBloqueo,
        ubicacionesPasillo,
        on="UbicacionID",
        how="inner"
    )

    ubicacionesLibresWMS = inventario.loc[
        inventario["Available stock/可用库存"] == 0,
        "cellNo"
    ]

    listaUbicaciones = ubicacionesVaciasWMS["UbicacionID"].tolist()

    return listaUbicaciones