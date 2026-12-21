import pandas as pd
import os
import sys
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from services.datos import obtenerInformacionRack, agregarEstadoCatalogo, obtenerInformacionGeneral
from services.datos import ubicacionesVacias

def obtenerRutaBase():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)

    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = obtenerRutaBase()
RUTA_DATA = os.path.join(BASE_DIR, "data")
RUTA_CATALOGO = os.path.join(RUTA_DATA, "Ubicaciones.xlsx")

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)
# Inicializacion de variables globales
inventario = None
catalogoEstados = None
listaGeneral = None

@app.route("/")
def main():
    """Carga los archivos del catalogo de ubicaciones y de ubicaciones bloqueadas al ingresar a la página.

    Returns:
        render: Retorna la página de inicio.
    """
    global catalogo, bloqueadas
    catalogo = pd.read_excel(RUTA_CATALOGO, sheet_name="Catalogo")
    bloqueadas = pd.read_excel(RUTA_CATALOGO, sheet_name="Bloqueadas")
    
    return render_template("index.html")

@app.route("/api")
def mainLayout():
    """Carga la información general del estado del almacen, en caso de que no se haya cargado cargado
    algún archivo de Excel manda un mensaje.

    Returns:
        array: Arreglo con la informacion de las ubicaciones.
    """
    if listaGeneral is None:
        return jsonify({
            "error": "No hay base de datos"
        })
    return jsonify(listaGeneral)

@app.route("/api/inventario", methods=["POST"])
def cargarInventario():
    """Cuando se carga un archivo de Excel se obtienen los resultados el inventario y a partir de ahí
    se verifica el estado de las ubicaciones y el calculo de las ubicaciones,

    Returns:
        array: Arreglo con la informacion de las ubicaciones.
    """
    global inventario, catalogoEstados, listaGeneral
    
    archivoWMS = request.files.get("archivoInventario")
    
    if archivoWMS == None or archivoWMS == "":
        return jsonify({
            "error": "No se selecciono una base de datos...",
        }), 400

    try :
        inventario = pd.read_excel(archivoWMS)
        catalogoEstados = agregarEstadoCatalogo(catalogo, inventario, bloqueadas)
        listaGeneral =  obtenerInformacionGeneral(inventario, catalogo, bloqueadas)
    
    except Exception as error: 
        return jsonify({
            "error": str(error)
        }), 400
    return jsonify({
            "mensaje": "Inventario actualizado correctamente",
            "listaDatos": listaGeneral
        })
    
@app.route("/api/<idRack>")
def informacionRack(idRack):
    """Se obtiene la información de un rack seleccionado por el usuario en el layout

    Args:
        idRack (String): Identificador del rack seleccionado.

    Returns:
        JSON: Información del rack.
    """
    if inventario is None or catalogoEstados is None:
        return jsonify({
            "error": "Seleccione una base de datos..."
        }), 400
        
    informacion = obtenerInformacionRack(idRack, inventario, catalogoEstados)
    return jsonify(informacion)

@app.route("/api/ubicaciones/<pasillo>")
def obtenerUbicaciones(pasillo):
    print("Pasillo: ", pasillo)
    # Funcion que obtenga los pasillos que se le piden
    ubicaciones = ubicacionesVacias(catalogo, inventario, bloqueadas, pasillo)
    ahora = datetime.now()
    fecha_archivo = ahora.strftime("%Y%m%d_%H%M%S")
    return jsonify({
        "ubicaciones": ubicaciones,
        "pasillo": pasillo,
        "fecha": fecha_archivo
    })

if __name__ == "__main__":
    app.run(debug=True)