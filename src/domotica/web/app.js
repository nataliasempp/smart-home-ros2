let estadoAnterior = null;
let enviando = false;
const elemento = id => document.getElementById(id);

// actualizar los valores con los deslizadores
function actualizarControles() {
    elemento("valorTemperatura").textContent = elemento("temperatura").value + " °C";
    elemento("valorLuminosidad").textContent = elemento("luminosidad").value + " lux";
}
elemento("temperatura").addEventListener("input", actualizarControles);
elemento("luminosidad").addEventListener("input", actualizarControles);

//historial de eventos
function registrarEvento(mensaje) {
    const evento = document.createElement("div");
    evento.className = "evento";
    const hora = document.createElement("time");
    hora.textContent = new Date().toLocaleTimeString("es-ES");
    evento.appendChild(hora);
    evento.appendChild(document.createTextNode(mensaje));
    const historial = elemento("historial");
    historial.querySelector("p")?.remove();
    historial.prepend(evento);
    // limitar el historial a 100 eventos
    while (historial.children.length > 100) {
        historial.lastElementChild.remove();
    }
}
function limpiarHistorial() {
    elemento("historial").replaceChildren();
}

// visualizar el estado de ROS
function textoEstado(valor) {
    if (valor === true) return "ON";
    if (valor === false) return "OFF";
    return "--";
}

// modificar visualmente cada actuador
function actualizarDispositivo(nombre, valor) {
    const tarjeta = elemento("estado-" + nombre);
    tarjeta.querySelector("strong").textContent = textoEstado(valor);
    tarjeta.classList.toggle("activo", valor === true);
}

// buscat acceso abierto
function accesoAbierto(accesos, tipo) {
    return accesos.some(acceso => acceso.toLowerCase().startsWith(tipo + "_")|| acceso.toLowerCase() === tipo);
}

// actualizar todos los elementos de la vivienda
function actualizarCasa(datos) {

    const conexion = elemento("conexion");

    conexion.textContent = datos.conectado === true
        ? "● Sensores conectados"
        : datos.conectado === false
            ? "● Sin comunicación con sensores"
            : "● Esperando watchdog";

    conexion.className = "conexion";
    if (datos.conectado === true) {
        conexion.classList.add("online");
    } else if (datos.conectado === false) {
        conexion.classList.add("offline");
    }

    elemento("temperaturaReal").textContent =
        datos.temperatura === null
            ? "-- °C"
            : datos.temperatura.toFixed(1) + " °C";

    elemento("luminosidadReal").textContent =
        datos.luminosidad === null
            ? "-- lux"
            : datos.luminosidad.toFixed(0) + " lux";

    elemento("presenciaReal").textContent =
        datos.presencia === null
            ? "--"
            : datos.presencia ? "Ocupada" : "Vacía";

    elemento("accesosReal").textContent =
        datos.presencia === null
            ? "--"
            : datos.accesos.length;

    // cambiar el aspecto de la casa según los actuadores
    const dispositivos = datos.dispositivos;

    actualizarDispositivo("luz", dispositivos.luz);
    actualizarDispositivo("calefaccion", dispositivos.calefaccion);
    actualizarDispositivo("alarma", dispositivos.alarma);

    elemento("salon").classList.toggle("iluminado", dispositivos.luz === true);
    elemento("lampara").classList.toggle("activo", dispositivos.luz === true);
    elemento("radiador").classList.toggle("activo", dispositivos.calefaccion === true);
    elemento("alarmaVisual").classList.toggle("activo", dispositivos.alarma === true);
    elemento("persona").classList.toggle("visible", datos.presencia === true);
    // representar accesos abiertos
    elemento("puerta").classList.toggle("abierto", accesoAbierto(datos.accesos, "puerta"));
    elemento("ventana").classList.toggle("abierto", accesoAbierto(datos.accesos, "ventana"));
    detectarCambios(datos);
    // iniciar los controles con la primera consulta real
    if (estadoAnterior?.temperatura == null && datos.temperatura !== null) {

        elemento("temperatura").value = datos.temperatura;
        elemento("luminosidad").value = datos.luminosidad;
        elemento("presencia").checked = datos.presencia;
        elemento("puertaAbierta").checked = accesoAbierto(datos.accesos, "puerta");
        elemento("ventanaAbierta").checked = accesoAbierto(datos.accesos, "ventana");
        actualizarControles();
    }
    estadoAnterior = datos;
}

// detectar cambios reales y registrarlos en el historial
function detectarCambios(datos) {
    if (estadoAnterior === null) {
        registrarEvento("Primera respuesta del servidor web");
        return;
    }
    if (datos.conectado !== estadoAnterior.conectado) {
        registrarEvento(
            datos.conectado === true
                ? "Comunicación con sensores establecida"
                : "Comunicación con sensores no confirmada"
        );
    }
    if (datos.presencia !== estadoAnterior.presencia) {
        registrarEvento(
            datos.presencia
                ? "Presencia detectada"
                : "Vivienda desocupada"
        );
    }
    if (datos.temperatura !== estadoAnterior.temperatura) {
        registrarEvento("Temperatura: " + datos.temperatura + " °C");
    }
    if (datos.luminosidad !== estadoAnterior.luminosidad) {
        registrarEvento("Luminosidad: " + datos.luminosidad + " lux");
    }
    if (JSON.stringify(datos.accesos) !== JSON.stringify(estadoAnterior.accesos)) {
        registrarEvento(
            datos.accesos.length
                ? "Accesos abiertos: " + datos.accesos.join(", ")
                : "Todos los accesos cerrados"
        );
    }
    for (const nombre of ["luz", "calefaccion", "alarma"]) {
        if (datos.dispositivos[nombre] !==
            estadoAnterior.dispositivos[nombre]) {
            registrarEvento(nombre + ": " +  textoEstado(datos.dispositivos[nombre]));
        }
    }
}

// comunicacion con el servidor web
async function consultarEstado() {
    try {
        const respuesta = await fetch("/api/estado", {
            cache: "no-store",
            signal: AbortSignal.timeout(3000)
        });
        if (!respuesta.ok) {
            throw new Error("Servidor no disponible");
        }
        const datos = await respuesta.json();
        actualizarCasa(datos);
    } catch (error) {
        elemento("conexion").textContent ="Servidor web desconectado";
        elemento("conexion").className = "conexion offline";
    } finally {
        // consultar otra vez al segundo
        setTimeout(consultarEstado, 1000);
    }
}

// leer los valores seleccionados por el usuario
function obtenerControles() {
    const accesos = [];
    if (elemento("puertaAbierta").checked) {
        accesos.push("puerta_principal");
    }
    if (elemento("ventanaAbierta").checked) {
        accesos.push("ventana_salon");
    }
    return {
        temperatura: Number(elemento("temperatura").value),
        luminosidad: Number(elemento("luminosidad").value),
        presencia: elemento("presencia").checked,
        accesos: accesos
    };
}


// enviar las nuevas condiciones a webBridge
async function aplicarSensores() {

    if (enviando) return;
    enviando = true;
    elemento("aplicar").disabled = true;
    elemento("resultado").textContent = "Enviando a ROS 2...";
    try {
        const respuesta = await fetch("/api/sensores", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(obtenerControles()),
            signal: AbortSignal.timeout(15000)
        });
        const resultado = await respuesta.json();

        if (!respuesta.ok || !resultado.exito) {
            throw new Error(resultado.mensaje);
        }
        elemento("resultado").textContent ="Parámetros enviados. Esperando lecturas de ROS 2.";
        registrarEvento("Nuevas condiciones enviadas a los sensores");

    } catch (error) {
        elemento("resultado").textContent = "Error: " + error.message;
        registrarEvento("Error al modificar los sensores");
    } finally {
        enviando = false;
        elemento("aplicar").disabled = false;
    }
}

// permitir abrir y cerrar accesos desd el plano
function alternarAcceso(tipo) {
    if (enviando) return;
    const control = elemento(tipo + "Abierta");
    control.checked = !control.checked;
    aplicarSensores();
}

// escenarios preconfigurados
const escenarios = {
    llegada: {
        temperatura: 21,
        luminosidad: 80,
        presencia: true,
        puerta: false,
        ventana: false
    },

    noche: {
        temperatura: 18,
        luminosidad: 10,
        presencia: true,
        puerta: false,
        ventana: false
    },

    ausencia: {
        temperatura: 21,
        luminosidad: 500,
        presencia: false,
        puerta: false,
        ventana: false
    },

    frio: {
        temperatura: 10,
        luminosidad: 200,
        presencia: true,
        puerta: false,
        ventana: false
    },

    intrusion: {
        temperatura: 21,
        luminosidad: 40,
        presencia: false,
        puerta: true,
        ventana: false
    }
};

function escenario(nombre) {

    if (enviando) return;

    const datos = escenarios[nombre];

    elemento("temperatura").value = datos.temperatura;
    elemento("luminosidad").value = datos.luminosidad;
    elemento("presencia").checked = datos.presencia;
    elemento("puertaAbierta").checked = datos.puerta;
    elemento("ventanaAbierta").checked = datos.ventana;

    actualizarControles();

    registrarEvento("Escenario seleccionado: " + nombre);

    aplicarSensores();
}

actualizarControles();
consultarEstado();