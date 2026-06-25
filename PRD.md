# 12. Laboratorio: Servidor MCP Local con GitHub Copilot en VS Code

**Vence:** 25 de junio de 2026 - 23:00

---

## Objetivo

Construir un **servidor MCP** local en Python, registrarlo en VS Code y utilizar sus herramientas desde **GitHub Copilot Chat en modo Agent**.

**Duración sugerida:** 60 minutos

**Meta:** Demostrar la comunicación entre Copilot (cliente) y `server.py` (servidor) mediante el protocolo MCP por `stdio`.

---

## Requisitos

- Carpeta `qaLabMcp` abierta en VS Code (no solo un archivo)
- Python instalado y extensión **Python** en VS Code
- GitHub Copilot Chat con sesión iniciada
- Instalar SDK:
  ```bash
  python -m pip install "mcp[cli]"

---

## Estructura del Proyecto

qaLabMcp/
├── server.py
├── .vscode/
│   └── mcp.json
├── datos_prueba.json
└── README.md

## Archivo .vscode/mcp.json
{
  "servers": {
    "qaLabMcp": {
      "type": "stdio",
      "command": "python",
      "args": ["server.py"]
    }
  }
}
## Archivo server.py
from mcp.server.fastmcp import FastMCP
import json
from typing import List, Dict, Any

server = FastMCP("qaLabMcp")

# ==================== TOOLS BASE ====================

@server.tool()
def validar_cliente(cip: str, telefono: str, email: str) -> Dict[str, Any]:
    """Valida y normaliza datos de un cliente."""
    cip = cip.strip()
    telefono = telefono.strip().replace(" ", "")
    email = email.strip().lower()
    
    return {
        "cip": cip,
        "telefono": telefono,
        "email": email,
        "valido": len(cip) >= 4 and "@" in email and len(telefono) >= 7
    }

@server.tool()
def generar_caso_prueba(endpoint: str, metodo: str, escenario: str) -> Dict[str, str]:
    """Genera un caso de prueba funcional."""
    return {
        "titulo": f"{metodo} {endpoint} - {escenario}",
        "pasos": [
            f"1. Realizar petición {metodo} a {endpoint}",
            f"2. Enviar datos de {escenario}",
            "3. Validar código de respuesta",
            "4. Validar estructura de respuesta"
        ],
        "datos_esperados": "Respuesta según el escenario definido"
    }

@server.tool()
def calcular_percentil_simple(valores: List[float], percentil: int) -> Dict[str, Any]:
    """Calcula un percentil simple de una lista de números."""
    if not valores:
        return {"error": "Lista vacía"}
    
    valores_ordenados = sorted(valores)
    n = len(valores_ordenados)
    indice = (percentil / 100) * (n - 1)
    k = int(indice)
    f = indice - k
    
    if k + 1 < n:
        resultado = valores_ordenados[k] + f * (valores_ordenados[k + 1] - valores_ordenados[k])
    else:
        resultado = valores_ordenados[k]
    
    return {
        "percentil": percentil,
        "valor": round(resultado, 2),
        "total_elementos": n
    }

# ==================== RETOS ====================

@server.tool()
def clasificar_error_http(status_code: int) -> str:
    """Clasifica el tipo de respuesta HTTP."""
    if 200 <= status_code <= 299:
        return "Éxito"
    elif 300 <= status_code <= 399:
        return "Redirección"
    elif 400 <= status_code <= 499:
        return "Error del cliente"
    elif 500 <= status_code <= 599:
        return "Error del servidor"
    else:
        return "Código desconocido"

@server.tool()
def evaluar_sla(p95_ms: int, limite_ms: int) -> Dict[str, Any]:
    """Evalúa si se cumple el SLA y devuelve diferencia."""
    cumple = p95_ms <= limite_ms
    diferencia = limite_ms - p95_ms
    return {
        "cumple": cumple,
        "p95_ms": p95_ms,
        "limite_ms": limite_ms,
        "diferencia_ms": diferencia
    }

@server.tool()
def validar_respuesta_api(status_code: int, tiempo_ms: int, limite_ms: int, tiene_token: bool) -> Dict[str, Any]:
    """Valida una respuesta completa de API."""
    es_2xx = 200 <= status_code <= 299
    tiempo_ok = tiempo_ms <= limite_ms
    valido = es_2xx and tiempo_ok and tiene_token
    
    return {
        "valido": valido,
        "status_code": status_code,
        "tiempo_ms": tiempo_ms,
        "tiene_token": tiene_token,
        "detalle": "Respuesta válida" if valido else "Respuesta inválida"
    }

@server.tool()
def buscar_cliente(cip: str) -> Dict[str, Any]:
    """Busca un cliente en datos_prueba.json."""
    try:
        with open("datos_prueba.json", "r", encoding="utf-8") as f:
            clientes = json.load(f)
        
        for cliente in clientes:
            if str(cliente.get("cip")) == str(cip):
                return {"encontrado": True, "cliente": cliente}
        
        return {"encontrado": False, "mensaje": f"Cliente con CIP {cip} no encontrado"}
    except FileNotFoundError:
        return {"error": "Archivo datos_prueba.json no encontrado"}
    except Exception as e:
        return {"error": str(e)}

# ==================== EJECUCIÓN ====================

if __name__ == "__main__":
    server.run()

Archivo datos_prueba.json
[
  {
    "cip": "12345",
    "nombre": "Juan Pérez",
    "email": "juan.perez@demo.com",
    "telefono": "66778899"
  },
  {
    "cip": "67890",
    "nombre": "María López",
    "email": "maria.lopez@demo.com",
    "telefono": "55443322"
  },
  {
    "cip": "11111",
    "nombre": "Carlos Ramírez",
    "email": "carlos.r@demo.com",
    "telefono": "99887766"
  }
]

## Instrucciones de Uso
1. Crear la carpeta .vscode y guardar mcp.json
2. Guardar server.py y datos_prueba.json
3. Compilar: python -m py_compile server.py
4. Iniciar servidor desde VS Code:
   Ctrl + Shift + P → MCP: List Servers → qaLabMcp → Start Server
5. Probar las tools desde Copilot Chat en modo Agent

## Pruebas Recomendadas

- validar_cliente con CIP 12345, teléfono 6677-8899, correo prueba@demo.com
- generar_caso_prueba para POST /api/login con credenciales inválidas
- calcular_percentil_simple percentil 95 de [120,130,150,300,90,100,500,220]
- clasificar_error_http(500)
- evaluar_sla(480, 500)
- validar_respuesta_api(200, 350, 500, true)
- buscar_cliente("12345")

## Entregables

- Repositorio GitHub con los 4 archivos (server.py, mcp.json, datos_prueba.json, README.md)
Capturas de pantalla de Copilot usando cada tool (base + 4 retos)