import { informacionGeneral, ordenarNumeroRacks, agregarClaseEstado } from './Utilidades.js'

const layout = document.querySelector("svg")
let ubicacionSeleccionada = ""
ordenarNumeroRacks()

fetch(`/api`, {
    method: 'GET'
})
    .then(response => {
        if (!response.ok) {
            throw new Error("Error al leer WMS")
        }
        return response.json()
    })
    .then(informacion => {
        informacionGeneral(informacion)
    })
    .catch(error => {
        console.error("Error al obtener datos: ", error)
    })


const inputArchivo = document.getElementById("archivoInventario")

inputArchivo.addEventListener("change", e => {
    const archivoWMS = inputArchivo.files[0]
    if (!archivoWMS) return

    const formulario = new FormData()
    formulario.append("archivoInventario", archivoWMS)

    fetch(`/api/inventario`, {
        method: 'POST',
        body: formulario
    })
        .then(response => {
            if (!response.ok) {
                throw new Error("Error al leer WMS")
            }
            return response.json()
        })
        .then(informacion => {
            informacionGeneral(informacion.listaDatos)
            inputArchivo.value = ""
        })
        .catch(error => {
            console.error("Error al obtener datos: ", error)
        })
})

layout.addEventListener("click", event => {
    if (event.target.tagName === "rect") {
        if (ubicacionSeleccionada == "") {
            ubicacionSeleccionada = event.target.id;
            const cuadro = document.getElementById(ubicacionSeleccionada)
            if (cuadro.classList.contains("seleccionado")) {
                cuadro.classList.remove("seleccionado")
            } else {
                cuadro.classList.add("seleccionado")
            }
        } else {
            const cuadroAnterior = document.getElementById(ubicacionSeleccionada)
            if (cuadroAnterior.classList.contains("seleccionado")) {
                cuadroAnterior.classList.remove("seleccionado")
            }
            ubicacionSeleccionada = event.target.id;
            const cuadro = document.getElementById(ubicacionSeleccionada)
            if (cuadro.classList.contains("seleccionado")) {
                cuadro.classList.remove("seleccionado")
            } else {
                cuadro.classList.add("seleccionado")
            }
        }
        consultarDatos(ubicacionSeleccionada)
    } else {
        console.log("Elemento no valido")
    }

})

function consultarDatos(idRack) {
    fetch(`/api/${idRack}`, {
        method: 'GET'
    })
        .then(response => {
            if (!response.ok) {
                throw new Error("Ocurrio un error")
            }
            return response.json()
        })
        .then(datos => {
            console.log(datos)
            const rackSeleccionado = document.getElementById('rack-seleccionado')
            rackSeleccionado.textContent = idRack
            const rackCompleto = document.querySelectorAll('.bahia')

            rackCompleto.forEach(bahia => {
                const idBahia = bahia.id
                const estado = bahia.querySelector('.estadoUbicacion')
                const cajas = bahia.querySelector('.cajasUbicacion')
                const idUbicacion = bahia.querySelector('.idUbicacion')
                const bahiaEncontrada = datos.find(rack => rack.Posicion == idBahia)

                if (!bahiaEncontrada) {
                    estado.textContent = "No disponible"
                    agregarClaseEstado(bahia, "noDisponible")
                    idUbicacion.textContent = ""
                    cajas.textContent = ""
                    return
                }

                agregarClaseEstado(bahia, bahiaEncontrada.Estado)
                estado.textContent = bahiaEncontrada.Estado
                cajas.textContent = bahiaEncontrada.Disponible + " Cajas"
                idUbicacion.textContent = bahiaEncontrada.UbicacionID
            })
        })
        .catch(error => {
            console.error("Hubo un error:", error);
        })
}