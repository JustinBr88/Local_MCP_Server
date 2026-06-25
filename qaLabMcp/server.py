from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("qaLabMcp")
DATA_FILE = Path(__file__).resolve().with_name("datos_prueba.json")


def _load_clients() -> list[dict[str, Any]]:
    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    clients = data.get("clientes", [])
    if not isinstance(clients, list):
        return []

    return [client for client in clients if isinstance(client, dict)]


@mcp.tool()
def validar_cliente(cliente: dict[str, Any]) -> dict[str, Any]:
    """Valida campos basicos de un cliente de prueba."""
    errores: list[str] = []
    requeridos = ["id", "nombre", "email", "documento", "estado"]

    for campo in requeridos:
        if not cliente.get(campo):
            errores.append(f"Falta el campo obligatorio: {campo}")

    email = str(cliente.get("email", ""))
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        errores.append("El email no tiene un formato valido")

    estado = str(cliente.get("estado", "")).lower()
    if estado and estado not in {"activo", "inactivo", "bloqueado", "pendiente"}:
        errores.append("El estado debe ser activo, inactivo, bloqueado o pendiente")

    return {
        "valido": not errores,
        "errores": errores,
        "cliente": cliente,
    }


@mcp.tool()
def generar_caso_prueba(funcionalidad: str, tipo: str = "positivo") -> dict[str, Any]:
    """Genera un caso de prueba simple para una funcionalidad dada."""
    tipo_normalizado = tipo.strip().lower() or "positivo"
    datos_por_tipo = {
        "positivo": {
            "precondiciones": ["Usuario autenticado", "Datos de entrada validos"],
            "datos": "Payload valido y completo",
            "resultado_esperado": "La operacion finaliza correctamente",
        },
        "negativo": {
            "precondiciones": ["Usuario autenticado"],
            "datos": "Payload incompleto o invalido",
            "resultado_esperado": "El sistema rechaza la operacion con un error controlado",
        },
        "borde": {
            "precondiciones": ["Usuario autenticado", "Limites funcionales identificados"],
            "datos": "Valores minimos, maximos o cercanos al limite",
            "resultado_esperado": "El sistema respeta las reglas de limite definidas",
        },
    }

    plantilla = datos_por_tipo.get(tipo_normalizado, datos_por_tipo["positivo"])

    return {
        "titulo": f"Validar {funcionalidad} - escenario {tipo_normalizado}",
        "tipo": tipo_normalizado,
        "precondiciones": plantilla["precondiciones"],
        "pasos": [
            f"Ingresar a la funcionalidad {funcionalidad}",
            f"Ejecutar la accion usando: {plantilla['datos']}",
            "Observar la respuesta del sistema",
        ],
        "resultado_esperado": plantilla["resultado_esperado"],
    }


@mcp.tool()
def calcular_percentil_simple(valores: list[float], percentil: float) -> dict[str, Any]:
    """Calcula un percentil con interpolacion lineal simple."""
    if not valores:
        return {"error": "La lista de valores no puede estar vacia"}

    if percentil < 0 or percentil > 100:
        return {"error": "El percentil debe estar entre 0 y 100"}

    ordenados = sorted(float(valor) for valor in valores)
    posicion = (len(ordenados) - 1) * (percentil / 100)
    inferior = math.floor(posicion)
    superior = math.ceil(posicion)

    if inferior == superior:
        resultado = ordenados[inferior]
    else:
        peso = posicion - inferior
        resultado = ordenados[inferior] + (ordenados[superior] - ordenados[inferior]) * peso

    return {
        "percentil": percentil,
        "resultado": round(resultado, 4),
        "valores_ordenados": ordenados,
        "cantidad": len(ordenados),
    }


@mcp.tool()
def clasificar_error_http(codigo_estado: int) -> dict[str, Any]:
    """Clasifica un codigo HTTP y sugiere foco de analisis QA."""
    if 100 <= codigo_estado <= 199:
        categoria = "informativo"
        accion = "Validar si el cliente maneja correctamente respuestas intermedias"
    elif 200 <= codigo_estado <= 299:
        categoria = "exitoso"
        accion = "Confirmar contrato de respuesta, datos y tiempos"
    elif 300 <= codigo_estado <= 399:
        categoria = "redireccion"
        accion = "Verificar Location, cache y comportamiento del cliente"
    elif 400 <= codigo_estado <= 499:
        categoria = "error_cliente"
        accion = "Revisar request, validaciones, permisos y datos enviados"
    elif 500 <= codigo_estado <= 599:
        categoria = "error_servidor"
        accion = "Escalar logs, trazas, dependencias y resiliencia del backend"
    else:
        categoria = "codigo_invalido"
        accion = "Usar un codigo HTTP entre 100 y 599"

    return {
        "codigo_estado": codigo_estado,
        "categoria": categoria,
        "accion_recomendada": accion,
    }


@mcp.tool()
def evaluar_sla(tiempo_respuesta_ms: float, sla_ms: float) -> dict[str, Any]:
    """Evalua si un tiempo de respuesta cumple un SLA en milisegundos."""
    if sla_ms <= 0:
        return {"error": "El SLA debe ser mayor a cero"}

    cumple = tiempo_respuesta_ms <= sla_ms
    diferencia = sla_ms - tiempo_respuesta_ms

    return {
        "cumple": cumple,
        "tiempo_respuesta_ms": tiempo_respuesta_ms,
        "sla_ms": sla_ms,
        "margen_ms": round(diferencia, 2),
        "estado": "dentro_del_sla" if cumple else "fuera_del_sla",
    }


@mcp.tool()
def validar_respuesta_api(
    codigo_estado: int,
    cuerpo: dict[str, Any],
    campos_obligatorios: list[str],
) -> dict[str, Any]:
    """Valida codigo HTTP exitoso y presencia de campos obligatorios en una respuesta API."""
    errores: list[str] = []

    if not 200 <= codigo_estado <= 299:
        errores.append(f"Codigo HTTP no exitoso: {codigo_estado}")

    for campo in campos_obligatorios:
        if campo not in cuerpo or cuerpo[campo] in (None, ""):
            errores.append(f"Falta el campo obligatorio o esta vacio: {campo}")

    return {
        "valida": not errores,
        "errores": errores,
        "codigo_estado": codigo_estado,
        "campos_obligatorios": campos_obligatorios,
    }


@mcp.tool()
def buscar_cliente(consulta: str) -> dict[str, Any]:
    """Busca clientes por id, nombre, email, documento, segmento o estado."""
    termino = consulta.strip().lower()
    if not termino:
        return {"resultados": [], "cantidad": 0, "mensaje": "La consulta no puede estar vacia"}

    resultados = []
    for cliente in _load_clients():
        valores_busqueda = [
            str(cliente.get("id", "")),
            str(cliente.get("nombre", "")),
            str(cliente.get("email", "")),
            str(cliente.get("documento", "")),
            str(cliente.get("segmento", "")),
            str(cliente.get("estado", "")),
        ]
        if any(termino in valor.lower() for valor in valores_busqueda):
            resultados.append(cliente)

    return {
        "resultados": resultados,
        "cantidad": len(resultados),
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
