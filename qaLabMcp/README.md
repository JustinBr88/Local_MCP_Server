# qaLabMcp

Servidor MCP local para tareas de QA, construido en Python con `FastMCP` desde `mcp.server.fastmcp` y transporte `stdio` para usarlo desde VS Code con Copilot Agent.

## Prerrequisitos

- Python 3.10 o superior.
- Visual Studio Code actualizado.
- GitHub Copilot habilitado con modo Agent.
- Paquete Python `mcp` instalado en el entorno que vaya a usar VS Code.

## Instalacion de dependencias

Desde la carpeta `qaLabMcp`, ejecutar:

```powershell
python -m pip install mcp
```

## Abrir el proyecto en VS Code

Abrir directamente la carpeta `qaLabMcp` en VS Code. Esto es importante porque la configuracion MCP usa `server.py` como argumento relativo:

```powershell
code qaLabMcp
```

## Configuracion MCP

El archivo `.vscode/mcp.json` registra el servidor local:

```json
{
  "servers": {
    "qaLabMcp": {
      "type": "stdio",
      "command": "python",
      "args": ["server.py"]
    }
  }
}
```

VS Code ejecuta `python server.py` y se comunica con el servidor por `stdio`. El servidor carga `datos_prueba.json` usando una ruta relativa a `server.py`, por lo que la busqueda de datos no depende del directorio actual del proceso.

## Uso con Copilot Agent

1. Abrir `qaLabMcp` en VS Code.
2. Confirmar que VS Code detecte el servidor MCP desde `.vscode/mcp.json`.
3. Abrir Copilot Chat en modo Agent.
4. Pedirle a Copilot que use las herramientas del servidor `qaLabMcp`.

## Herramientas disponibles

- `validar_cliente`: valida campos basicos de un cliente.
- `generar_caso_prueba`: genera un caso de prueba positivo, negativo o de borde.
- `calcular_percentil_simple`: calcula percentiles con interpolacion lineal simple.
- `clasificar_error_http`: clasifica codigos HTTP y sugiere foco QA.
- `evaluar_sla`: evalua si un tiempo de respuesta cumple un SLA.
- `validar_respuesta_api`: valida codigo HTTP exitoso y campos obligatorios.
- `buscar_cliente`: busca clientes de prueba en `datos_prueba.json`.

## Prompts de ejemplo

### validar_cliente

```text
Usa qaLabMcp para validar este cliente: {"id":"CLI-2001","nombre":"Ana Lopez","email":"ana.lopez@example.com","documento":"35111222","estado":"activo"}
```

### generar_caso_prueba

```text
Usa qaLabMcp para generar un caso de prueba negativo para login con usuario bloqueado.
```

### calcular_percentil_simple

```text
Usa qaLabMcp para calcular el percentil 95 de estos tiempos: [120, 180, 210, 240, 390, 410].
```

### clasificar_error_http

```text
Usa qaLabMcp para clasificar el error HTTP 503 y decirme donde enfocar el analisis QA.
```

### evaluar_sla

```text
Usa qaLabMcp para evaluar si una respuesta de 850 ms cumple un SLA de 1000 ms.
```

### validar_respuesta_api

```text
Usa qaLabMcp para validar una respuesta API con codigo 200, cuerpo {"id":"CLI-1001","estado":"activo"} y campos obligatorios ["id", "estado", "email"].
```

### buscar_cliente

```text
Usa qaLabMcp para buscar clientes premium.
```

## Validacion de sintaxis

Desde la carpeta raiz del repositorio:

```powershell
python -m py_compile qaLabMcp/server.py
```

## Capturas entregables

Para documentar la entrega, se recomiendan estas capturas:

1. Carpeta `qaLabMcp` abierta en VS Code con `server.py`, `datos_prueba.json`, `README.md` y `.vscode/mcp.json` visibles.
2. Archivo `.vscode/mcp.json` mostrando la configuracion del servidor MCP.
3. Copilot Agent invocando una herramienta, por ejemplo `buscar_cliente`.
4. Respuesta de Copilot mostrando el resultado devuelto por la herramienta MCP.
5. Terminal con `python -m py_compile qaLabMcp/server.py` ejecutado correctamente.
