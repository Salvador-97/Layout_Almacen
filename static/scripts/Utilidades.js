export function informacionGeneral(informacion) {
    const totalUbicaciones = informacion[0]
    const ubicacionesDisponibles = informacion[1]
    const ubicacionesOcupadas = informacion[2]
    const ubicacionesBloqueadas = informacion[3]

    const total = document.getElementById('total')
    const disponibles = document.getElementById('disponibles')
    const ocupadas = document.getElementById('ocupadas')
    const bloqueadas = document.getElementById('bloqueadas')
        
    total.textContent = totalUbicaciones
    disponibles.textContent = ubicacionesDisponibles
    ocupadas.textContent = ubicacionesOcupadas
    bloqueadas.textContent = ubicacionesBloqueadas
}

export function ordenarNumeroRacks() {
    const racks = document.querySelectorAll('.elementoRack')
    
    racks.forEach(rack => {
        const rectangulo = rack.querySelector('.rectangulo')
        const texto = rack.querySelector('.texto')

        const x = parseFloat(rectangulo.getAttribute('x'))
        const width = parseFloat(rectangulo.getAttribute('width'))
        const y = parseFloat(rectangulo.getAttribute('y'))
        const height = parseFloat(rectangulo.getAttribute('height'))

        const centroX = x + (width / 2)
        const centroY = y + (height - 18)

        texto.setAttribute('x', centroX)
        texto.setAttribute('y', centroY)
    })
}

export function agregarClaseEstado(bahia, estado) {
    switch(estado){
        case "Disponible":
            bahia.classList.remove("bahia-vacia")
            bahia.classList.remove("bahia-bloqueada")
            bahia.classList.remove("bahia-noDisponible")
            bahia.classList.remove("bahia-ocupada")
            bahia.classList.add("bahia-disponible")
            break
        case "Vacia":
            bahia.classList.remove("bahia-disponible")
            bahia.classList.remove("bahia-bloqueada")
            bahia.classList.remove("bahia-noDisponible")
            bahia.classList.remove("bahia-ocupada")
            bahia.classList.add("bahia-vacia")
            break
        case "Bloqueada":
            bahia.classList.remove("bahia-vacia")
            bahia.classList.remove("bahia-disponible")
            bahia.classList.remove("bahia-noDisponible")
            bahia.classList.remove("bahia-ocupada")
            bahia.classList.add("bahia-bloqueada")
            break
        case "Ocupada":
            bahia.classList.remove("bahia-vacia")
            bahia.classList.remove("bahia-bloqueada")
            bahia.classList.remove("bahia-disponible")
            bahia.classList.remove("bahia-noDisponible")
            bahia.classList.add("bahia-ocupada")
            break
        case "noDisponible":
            bahia.classList.remove("bahia-vacia")
            bahia.classList.remove("bahia-bloqueada")
            bahia.classList.remove("bahia-disponible")
            bahia.classList.remove("bahia-ocupada")
            bahia.classList.add("bahia-noDisponible")
            break
    }
}

const abrirModal = document.getElementById('ubicaciones-libres')
const modal = document.getElementById('modal-ubicaciones')

abrirModal.addEventListener('click', e => {
    modal.showModal()
    }
)

const listaUbicaciones = document.querySelector('.lista-ubicaciones')
    listaUbicaciones.addEventListener('click', e => {
        const elemento = e.target.closest('li');
        const pasillo = elemento.getAttribute('value')
        fetch(`/api/ubicaciones/${pasillo}`)
        .then(response => {
            if (!response.ok) {
                throw new Error("Error al leer WMS")
            }
            return response.json()
        }).then(datos => {
            const textoTxt = datos.ubicaciones.join("\n");
            descargarTXT("ubicaciones_vacias_" + datos.pasillo + "_" + datos.fecha + ".txt", textoTxt)
        })
    })

function descargarTXT(nombreArchivo, datos){
    const blob = new Blob([datos], { type: "text/plain;charset=utf-8" })
    const url = URL.createObjectURL(blob)
    const enlaceTemp = document.createElement('a')
    enlaceTemp.href = url
    enlaceTemp.download = nombreArchivo

    document.body.appendChild(enlaceTemp)
    enlaceTemp.click()
    document.body.removeChild(enlaceTemp)

    URL.revokeObjectURL(url)
}