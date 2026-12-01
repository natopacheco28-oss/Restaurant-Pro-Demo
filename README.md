# Restaurante Pro — DEMO (7 días)

**Punto de venta y administración para restaurantes en Windows** — versión DEMO
con **TODAS las funciones** de Restaurante Pro y una única diferencia: la
prueba dura **7 días por PC**. Al vencer, el software **ya no arranca** y
muestra el mensaje de prueba concluida con el contacto del desarrollador.

Desarrollado por **Nathanael Pacheco** · WhatsApp **9861107921**.

> La seguridad de esta demo es la misma implementación verificada en
> **ABCell Pro Demo** (`trial.py`): prueba local de 7 días vinculada al
> hardware (HWID) y resistente a borrado de carpetas y manipulación del reloj.

---

## ⏱️ Prueba de 7 días (diferencia con la versión completa)

| Aspecto | Comportamiento de la demo |
|---|---|
| Duración | 7 días naturales (168 horas) desde la **primera apertura** en la PC |
| Alcance | **Todas las funciones activas** (no hay módulos bloqueados) |
| Vinculación | La prueba queda atada al **HWID** de la PC (no se traslada a otro equipo) |
| Al vencer | El programa **no arranca**: mensaje «Tu prueba gratis ha concluido…» + contacto del desarrollador. Los datos **no se borran** |
| Reloj | Si se atrasa o congela el reloj de la PC, se bloquea |

Mensaje al vencer (ventana al intentar abrir el programa):

```
Tu prueba gratis ha concluido. Esta demo dura 7 días por PC y ya no se
puede ejecutar.

— Para solicitar la versión completa contacta al desarrollador:
  Nathanael Pacheco · WhatsApp 9861107921.

Tus datos no se han borrado.
```

### 🔒 Seguridad por HWID (misma de ABCell Pro Demo)

- **Huella de hardware**: MachineGuid de Windows + CPU + placa base + disco
  (WMI, sin ventana de consola). Hash SHA-256 estable por PC.
- **Registros firmados con HMAC**: editar fechas a mano invalida el registro.
- **La prueba vive FUERA de la carpeta del programa**, en 4 lugares a la vez
  (borrar solo uno NO reinicia el plazo):
  1. `%LOCALAPPDATA%\RestauranteProDemo7Dias\trial.json` (registro principal).
  2. Registro de Windows `HKCU\Software\RestaurantePro\RestauranteProDemo7Dias`
     (valores `TrialState` y `EnrollState`).
  3. **Inscripción de la PC** (`enrollment.json` en el perfil + registro) —
     si el cliente borra el registro principal, la inscripción sigue viva y
     **impide reiniciar la prueba**.
  4. Copias extra: `data\.restpro_enroll.json` (oculta y de sistema en
     Windows) y `%APPDATA%\RestauranteProDemo\enrollment.json`.

Escenarios cubiertos (probados en `tests/test_trial.py`):

- ✅ Borrar las carpetas del programa (`data/`, `backups/`, descomprimir de
  nuevo) → la prueba **continúa** sin reiniciar el plazo.
- ✅ Borrar además el registro del perfil → la **inscripción** bloquea.
- ✅ Copiar el programa a otra PC → HWID distinto → bloqueado.
- ✅ Atrasar el reloj de la PC → bloqueado (marca de nivel máximo + ancla
  monotónica).
- ✅ Editar el registro de la prueba → HMAC inválido → bloqueado.
- ✅ BD existente sin registro de prueba → no se concede una prueba nueva.

Es una disuasión robusta, no un DRM inviolable: borrar **todos** los
registros (perfil + registro de Windows + copias), cambiar de perfil de
usuario, reinstalar el sistema o modificar el hardware puede eludir un
control local.

---

## ✨ Funciones incluidas (todas)

### 🧾 1. Caja (punto de venta)
- Cuadrícula de productos por categoría con búsqueda rápida.
- Carrito con cantidades, **notas por producto** («sin cebolla»), descuento
  (monto o %) y propina opcional (con % sugerido configurable).
- Tipo de pedido: **Mesa / Para llevar / A domicilio** (con cliente).
- Métodos de pago: **efectivo, tarjeta, transferencia**, con cálculo de cambio.
- **«Cobrar» abre la ventana de cobro y comanda**: al confirmar se cobra y la
  comanda («Pagada · venta #…») llega a Cocina. Lo ya enviado con
  «Comanda (F2)» no se repite.
- **Apertura y cierre de caja (corte)**: fondo inicial, ventas por método de
  pago, efectivo esperado y diferencia.
- Ticket impreso al cobrar y **reimpresión de tickets anteriores**.
- El inventario se descuenta automáticamente por las **recetas** ligadas.

### 📚 2. Catálogo
- Productos y categorías: nombre, precio, categoría, imagen opcional
  (se copia a `data/imgs`) y disponibilidad.
- **Receta opcional**: insumos del inventario que consume cada producto.
- Alta/edición/baja con confirmación y validación; listas se actualizan al
  instante **sin reiniciar**.

### 👥 3. Clientes y puntos de fidelidad
- Pestaña **Clientes**: alta/edición/baja con nombre, teléfono y notas.
- **Puntos de fidelidad** configurables (valor del punto y regla de compra);
  saldo en puntos y pesos, historial de puntos y ajuste manual.
- Los clientes se registran en automático al vender.

### 📦 4. Inventario (almacén con 5 vistas)
- **Insumos**: unidad, stock, mínimo, **ideal de reposición**, costo,
  proveedor e insignias de estado (Normal / Bajo / Agotado).
- **Kardex inmutable** (entradas, salidas, mermas, ajustes y consumo por
  venta) con lote, costo y usuario; exportación a Excel/CSV.
- **Por caducar**: lotes con fecha de caducidad, aviso por insumo o global,
  salidas **PEPS/FEFO** y semáforo vencido/próximo/vigente.
- **Listas de compras** automáticas según ideal de reposición.

### 📑 5. Comandas / Cocina
- Servidor de red local (puertos 5510-5515) para las APK de meseros/cocina;
  comandas en vivo con estados (pendiente, preparando, servida, pagada).
- Panel «Conexión de teléfono» con IP detectada y prueba de puerto.

### 📊 6. Estadísticas y reportes
- Ventas por día/mes, productos más vendidos, horarios pico, métodos de
  pago, **exportación a Excel** y gráficas.

### 🛒 7. Compras y proveedores
- Listas de compras, órdenes a proveedores, gastos y categorías de gasto
  (Administración).

### ⚙️ 8. Configuración y seguridad
- Datos del restaurante, logo, impresora térmica (58/80 mm, ESC/POS),
  respaldos automáticos y manuales, recordar usuario, **inicio de sesión
  local sin internet vinculado al HWID**, usuario maestro del desarrollador
  (Ctrl+M fija las credenciales del negocio), modo oculto y más.

---

## 🚀 Uso

**Windows (empaquetado):**
1. Descarga `RestauranteProDemo-Setup.exe` (o el ZIP portable) del
   artefacto/Release de GitHub Actions.
2. Instala/extrae y ejecuta `RestauranteProDemo.exe`.
3. La prueba inicia sola en el primer arranque. La ventana de inicio de
   sesión muestra los **días restantes** y el contacto del desarrollador.

**Desarrollo:**
```bash
pip install -r requirements.txt -r requirements-dev.txt
python main_qml.py        # interfaz QML (la del .exe)
python main.py            # interfaz de widgets (legado)
```

La primera sesión usa las credenciales de fábrica del desarrollador
(`nato` / `1208`) para fijar las del negocio (Ctrl+M), igual que la versión
completa.

---

## 🧪 Pruebas

```bash
pytest -q                                   # toda la suite (incluye trial.py)
python scripts/smoke_test.py                # humo de importación
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python scripts/smoke_qml.py
```

`tests/test_trial.py` y `tests/test_demo_trial.py` cubren la prueba de 7
días con relojes y almacenes aislados (nunca tocan el perfil real).

## 📦 Empaquetado

```bash
pyinstaller restaurante_pro_demo.spec --noconfirm   # dist/RestauranteProDemo/
```

El CI (`.github/workflows/build-demo.yml`) ejecuta las pruebas, compila el
EXE con PyInstaller, verifica red y firewall en un runner real de Windows,
compila el instalador (Inno Setup) y publica ZIP + `RestauranteProDemo-Setup.exe`.

**Nota de CI:** los humos usan `RESTPRO_SMOKE` / `RESTPRO_SKIP_LOGIN`, que
omiten la puerta de la demo para no iniciar una prueba en el runner
(modo diagnóstico, jamás en producción).

## 📁 Estructura

```
RestauranteProDemo/
├── RestauranteProDemo.exe  (o main_qml.py en desarrollo)
├── trial.py                ← prueba de 7 días por HWID (ABCell Pro Demo)
├── app/                    ← núcleo, servicios, puente QML, interfaz
├── assets/                 ← logo e icono
├── data/                   ← BD, config, imágenes, logs (se crea sola)
├── backups/                ← respaldos (se crea sola)
└── installer/RestauranteProDemo.iss
```

Toda la información vive junto al programa (filosofía portable de ABCell Pro);
desinstalar **no** borra `data\` ni `backups\`.
