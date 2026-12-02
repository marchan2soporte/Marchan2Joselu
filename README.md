# Marchan2 0.31 — JoseluIA

Copia de desarrollo **Marchan2Joselu**, creada el 26/10/2026 a partir de [Marchan2Pedro](https://github.com/marchan2soporte/Marchan2Pedro) en la base 0.21. Conserva el historial original; los cambios de esta copia se publican en Marchan2Joselu. Consulta [BASE_PEDRO.md](BASE_PEDRO.md) para el resumen de la revisión.

## Abrir
Extrae TODO el ZIP y conserva _internal junto a los dos ejecutables.
Cierra las versiones anteriores. Abre Marchan2_Administracion.exe para administrar, Marchan2_TPV.exe para vender y Marchan2_Servidor.exe en el equipo principal si usas móviles, monitores de cocina u otros TPV en red. Cada una se abre en su propia ventana de Windows (no en el navegador) y ambas comparten los datos del equipo. Al cerrar la ventana se detiene la aplicación.
Primer acceso: ADMIN / PIN 1234. Si ya habías cambiado el PIN, conserva el tuyo.
En Administración → Puntos de venta puedes configurar varios puestos y activar el que usa este TPV local. Instala primero la impresora de red en Windows para asignarla como cola de tickets o cocina. Si no hay cola asignada, «Ver cuenta» abre el diálogo de impresión de Windows. La IP guardada para el diagnóstico de red no es un destino de impresión. El puerto COM de balanza queda preparado para conectar un modelo con protocolo conocido.
En Plantillas de ticket, la vista previa usa el mismo formato que «Ver cuenta». Marca «Asignar este diseño al TPV activo al guardar» para aplicarlo al puesto en uso; una asignación directa del puesto prevalece sobre la plantilla predeterminada. En Puntos de venta → Impresoras puedes asignar colas de Windows al ticket de prueba y al informe Z, elegir impresión manual o automática del ticket y crear rutas de cocina por BARRA/COCINA y centro. Para una impresora Concod con controlador «Generic / Text Only», elige «Texto RAW» en el ticket, el Z y las rutas de cocina. El papel de 80 mm admite inicialmente 48 columnas; puedes ajustar columnas, líneas de avance y corte por destino. Prueba primero «Sin corte» y después «Corte parcial» solo si el equipo dispone de cortador ESC/POS compatible. El modo «Automático» intenta reconocer ese controlador. «Imprimir prueba» permite elegir RAW y envía una hoja real. Los trabajos fallidos aparecen para reintentarlos; comprueba la entrega con la impresora física.
Para probar dispositivos, guarda y activa el perfil. «Comprobar red» verifica la conexión TCP de la IP local y el puerto indicados sin imprimir; «Ver puertos COM» y «Leer balanza» prueban la lectura serie a la velocidad configurada. Los informes X/Z de jornada se abren desde Caja y jornada; usan el destino de impresión de Z del puesto. El antiguo resumen de prueba por fecha se conserva como compatibilidad interna, separado de los cierres nuevos.
Windows 10/11 de 64 bits con Microsoft Edge WebView2 (incluido en Windows 11 y en Windows 10 actualizado); no requiere instalar Python ni conexión a Internet. Si WebView2 no está disponible, la aplicación se abre en el navegador como antes.

## Novedades 0.31 · el servidor nuevo sustituye al antiguo

- **Sustitución automática del servidor antiguo**: si al abrir el TPV, la Administración o Marchan2 Servidor sigue en marcha un servidor de una versión anterior, se detiene y arranca el de la versión instalada. Así el monitor de cocina, el icono junto a la hora y las copias de seguridad son siempre los de la versión nueva.
- **Versión visible** en la ventana del servidor.
- **Buscar actualizaciones** desde la ventana del servidor: consulta la última versión publicada y abre su página de descarga.
- **Mensajes a cocina**: desde el TPV (Otros → Mensaje a cocina, o en el móvil desde el menú) se envía un aviso a todos los monitores o a un tipo de preparación, con mensajes rápidos («Prisa, por favor», «Mesa esperando»…). En el monitor aparece arriba con sonido hasta que cocina pulsa «Visto».

## Novedades 0.30 · acceso, teclado, fichaje y gestión del servidor

- **Nueva pantalla de acceso**: los usuarios arriba, en tarjetas grandes; al tocar uno se abre una ventana para el PIN con teclado en pantalla y puntos de progreso.
- **Teclado del ordenador**: el PIN y los buscadores funcionan con el teclado físico, también en pantallas táctiles (allí no se abre el teclado del sistema). En la venta puedes empezar a escribir para buscar un producto.
- **Atajos**: F2 cobrar, F3 enviar a cocina, F4 o «/» buscar, F6 pide la cuenta, F7 repetir ronda, F8 mesas.
- **Gestión de usuario y fichaje**: toca tu nombre (arriba a la derecha) para fichar entrada o salida, cambiar de usuario o elegir el bloqueo automático. **Quien no es administrador tiene que fichar para comandar** (abrir mesa, añadir, enviar o marchar). Al entrar sin fichar se ofrece fichar. En Administración → Usuarios se ve quién está en turno y se puede corregir un fichaje.
- **Bloqueo automático** del TPV del ordenador tras 10 minutos sin uso (5, 10, 30 o desactivado en el menú del usuario).
- **Logotipos en los tickets**: ahora también JPEG (antes solo PNG), con tramado para impresoras térmicas.
- **Gestión desde el servidor** (ventana de estado y menú del icono junto a la hora): crear copias de seguridad, abrir su carpeta, **reiniciar el servicio** y la sección de **licencia**.
- **Licencias (preparación)**: base para la suscripción mensual y las demos con códigos firmados digitalmente (Ed25519) que no se pueden falsificar, y herramienta del fabricante `herramientas/licencias.py`. **Aún no se activa ni bloquea nada**: hasta configurar la clave del fabricante, Marchan2 funciona sin restricciones.

## Novedades 0.29 · icono del servidor y monitor de cocina

- **Icono de Marchan2 Servidor junto a la hora** (área de notificación), presente mientras el servidor está en marcha. Doble clic abre el estado del servidor; con el botón derecho: «Abrir server.cfg» y «Detener servidor». Para que esté siempre visible y no en la flecha ^ de iconos ocultos, arrástralo a la barra o actívalo en Configuración de Windows → Personalización → Barra de tareas → Otros iconos de la bandeja del sistema.
- **Corregido el monitor de cocina**: una capa oscura invisible tapaba la pantalla y no dejaba escribir el código ni elegir el monitor.
- En el propio equipo del servidor, el monitor de cocina no pide código de emparejamiento.

## Novedades 0.28 · servidor, monitores de cocina y cierre flexible

- **Marchan2 Servidor y server.cfg (como en Ágora).** El servidor arranca solo y **en segundo plano** al abrir el TPV o la Administración en el equipo principal, y sigue funcionando aunque se cierren. Usa `%LOCALAPPDATA%\Marchan2\server.cfg` (puerto, interfaz y nombre), que se crea la primera vez. `Marchan2_Servidor.exe` abre su **ventana de estado** (dirección para los móviles, monitores de cocina `/cocina`, código de emparejamiento, dispositivos y el botón «Detener servidor»); cerrar esa ventana no detiene el servidor. Detén el servidor antes de actualizar Marchan2.
  - **Otros TPV de la red:** en su `server.cfg`, `[cliente] servidor = IP:PUERTO`. `Marchan2_TPV.exe` abrirá el TPV del servidor, sin base de datos propia.
  - La primera vez, Windows pedirá permiso del firewall para «Marchan2_Servidor»: acéptalo en redes privadas.
  - Reserva en el router una IP fija para el servidor: si la dirección cambia, los móviles tendrán que emparejarse otra vez.
- **El móvil ya no se desvincula al salir de la app**: el emparejamiento se guarda también en una cookie de larga duración y la sesión del camarero se mantiene (12 horas) aunque se cierre el navegador. Se puede instalar como app (manifiesto web).
- **Plano de mesas en el móvil**: botón «Plano / Lista» en Mesas, con la forma y la posición dibujadas en Administración.
- **Cerrar jornada con cuentas abiertas**: al cerrar, si hay cuentas pendientes, pregunta si quieres **cobrarlas** (muestra solo las pendientes y vuelve a la lista tras cada cobro) o **dejarlas abiertas** para la siguiente jornada. Las que quedan abiertas figuran en el informe Z.
- **Al cobrar una mesa**: pregunta «¿Imprimir el ticket?» (o avisa si se imprimió automáticamente), muestra el cambio y sale a las mesas.
- **Monitores de cocina independientes** (`http://IP:PUERTO/cocina`): fuera del TPV. Cada pantalla se empareja y elige su monitor. Comandas con cronómetro y colores, marcar listo por comanda o por plato, recuperar comandas listas (15 min), pantalla completa y, en ⚙, disposición **desde la izquierda, desde la derecha o apiladas como papel pinchado**, tipo de aviso y **volumen del pitido**.
- **Administración → Monitores de cocina**: crear monitores, elegir los tipos de preparación que muestran, disposición, sonido, volumen y minutos de aviso.
- **Administración → Tipos de preparación**: ahora se pueden crear (FRÍOS, CALIENTES…), cambiar de nombre y color y eliminar si no tienen productos. Se usan en productos, impresoras de cocina y monitores.
- **Productos agotados**: Otros → Agotados (o el botón del móvil). Lo agotado se ve tachado y no se puede vender hasta desmarcarlo.

## Novedades 0.27 · impresión con diseño, cobro desde el móvil y rondas

- **Tickets que salen igual que la vista previa.** Nuevo motor de impresión con una sola maqueta:
  - Impresoras con controlador de Windows: fuente monoespaciada ajustada al ancho del papel, negritas, tamaños grandes, alineación, líneas separadoras y logotipo.
  - Impresoras térmicas en RAW («Generic / Text Only»): mismas opciones con comandos ESC/POS (alineación, negrita, doble tamaño, logotipo en trama y corte).
- **Plantillas con diseño** (Administración → Plantillas de ticket): alineación de cabecera y pie, nombre y TOTAL en grande, tipo de separador y logotipo PNG impreso. La vista previa **«Impresión exacta»** es la imagen que se envía a la impresora. «Ver cuenta» en el TPV y en el móvil también muestra el ticket tal cual se imprime.
- **Comanda de cocina más legible**: mesa y platos en grande y notas destacadas.
- **Impresión más rápida**: antes se consultaba el controlador con PowerShell en cada impresión (unos 5 s en este equipo); ahora se usa la API de Windows (0,05 s la primera vez y en caché después).
- **Cobro desde el móvil, opcional**: en el TPV, Otros → Comandero móvil → «Permitir cobrar desde el móvil». Desactivado por defecto: el servidor rechaza el cobro desde los móviles si no está activado. Se ha corregido el fallo que impedía cobrar por wifi (`crypto.randomUUID` solo existe en HTTPS). Si hay productos sin enviar, la barra muestra «Enviar» y «€» a la vez.
- **PIN con el teclado del programa**: en móviles y pantallas táctiles el PIN y el código de emparejamiento no abren el teclado del sistema. Las notas siguen usando el teclado del móvil.
- **Repetir ronda** (↻): vuelve a añadir la última ronda enviada de la mesa con un toque, tras confirmar.
- **Pide la cuenta** (🧾): marca la mesa en azul en el plano y en el móvil, y si hay impresora de tickets, imprime la cuenta.

## Novedades 0.26 · comandero móvil táctil

- **Comandero móvil rediseñado desde cero** para el teléfono. Se activa solo en pantallas estrechas:
  - **Mesas**: botones grandes en 3 columnas, en naranja si están ocupadas (rojo si llevan más de 90 min) con importe y tiempo, y aviso ♨ en cocina o ✓ listo. Barra inferior con Venta rápida, Para llevar y Cocina.
  - **Cuenta**: pestañas **Carta** y **Cuenta**, búsqueda, familias y categorías deslizables, y productos en tarjetas grandes con botón ＋.
  - **Líneas**: botones − y + para cambiar la cantidad, 📝 nota, ↗ marchar y 🗑 quitar.
  - **Barra inferior fija**: muestra el total y un único botón principal que cambia según el momento: «Enviar a cocina (n)», «Cobrar» o «Ver cuenta».
  - **Hojas deslizantes**: formatos, comensales, cobro y la hoja «⋯» con comensales, cliente, servicio, cambiar de mesa, unir, invitar, descuento, ver cuenta, cobrar y cancelar.
  - Vibración al tocar, se actualiza sola cada 10 s y aprovecha la pantalla completa en móviles con muesca. Se puede «Añadir a pantalla de inicio».
- **Aviso «Listo para servir»**: cuando cocina o barra marca una comanda como lista, el móvil del camarero que abrió la cuenta muestra un aviso, vibra y suena.
- **Notas rápidas de preparación** (Administración → Notas de preparación): botones como «SIN CEBOLLA», «POCO HECHO» o «SALSA APARTE» para poner notas con un toque, en el TPV y en el móvil.

## Novedades 0.25 · carta avanzada, cocina, copias y comandero

- **Tarifas y happy hour** (Administración → Tarifas): ajustes en % por centro de venta, días, franja horaria y categorías, con prioridad. Se aplican al añadir la línea; la cuenta muestra la tarifa y el TPV avisa cuando hay una tarifa horaria activa. Informe «Tarifas».
- **Menús** (Administración → Menús): convierte un producto (p. ej. «MENÚ DEL DÍA») en un menú con apartados. En el TPV se eligen los platos; cocina los recibe con su orden y la cuenta cobra el precio del menú. El menú se cancela entero. Informe «Productos en menús».
- **Monitor de cocina**: cronómetro por comanda (naranja a los 10 min, rojo a los 20), aviso sonoro de comanda nueva (se puede silenciar), refresco cada 15 s e informe «Tiempos de preparación».
- **Escandallos** (Administración → Escandallos): ingredientes del almacén por producto o formato. Al cerrar una cuenta se descuentan automáticamente del almacén. Informes «Rentabilidad de la carta», «Márgenes por categorías» y «Márgenes por familias».
- **Copias de seguridad** (Administración → Copias de seguridad): una diaria automática, otra en cada cierre de jornada y las manuales. Elige la carpeta (mejor un disco externo o USB) y cuántas conservar. Restaurar guarda antes una copia del estado actual.
- **Comandero móvil**: en el TPV principal, Otros → Comandero móvil (administrador). Actívalo, reinicia el TPV y abre en el móvil la dirección que aparece (misma wifi). Cada móvil se empareja una vez con un código de 6 cifras y luego entra con su usuario y PIN. Los móviles se pueden revocar y desde ellos no se puede cerrar la aplicación. Usa solo la wifi privada del local: la conexión en la red local no va cifrada. Windows pedirá permiso del firewall la primera vez.
- **VeriFactu (preparación)** (Administración → VeriFactu): registro interno de altas encadenado con huella SHA-256, comprobación de la cadena y enlace de cotejo del entorno de pruebas de la AEAT. **No envía nada a la AEAT, no está homologado y los tickets siguen siendo no fiscales.** Desactivado por defecto; necesita el NIF en Empresa.
- **Rediseño**: cobro en efectivo en dos columnas sin desplazamiento, tablas, informes y directorio de administración renovados, y diseño adaptado al móvil.

## Novedades 0.24 · funciones de hostelería

Basadas en el estudio de Ágora, Numier y Qamarero ([ESTUDIO_COMPETENCIA.md](ESTUDIO_COMPETENCIA.md)).
- **Plano de sala**: dibújalo en Administración → Plano de mesas (arrastrar, forma y plazas). En el TPV, Mesas muestra Plano o Lista con comensales, tiempo de ocupación y cliente.
- **Comensales**: se piden al abrir una mesa y se editan desde la cuenta.
- **Clientes**: nueva vista en el TPV y en Administración, con contacto, NIF, dirección, notas, alergias, VIP, visitas y gasto. Asigna el cliente a la cuenta; si tiene alergias, la cuenta avisa de los productos que las contienen.
- **Alérgenos y favoritos**: Administración → Alérgenos marca los 14 alérgenos de cada producto y los favoritos. El TPV muestra las siglas en cada tecla y añade las pestañas ★ Favoritos y 🔥 Más vendidos.
- **Tipo de servicio**: mesa, barra, para llevar o domicilio (con dirección). Botones rápidos Para llevar y Domicilio en Mesas.
- **Invitar** una línea o toda la cuenta con motivo, **Dto. ticket** en porcentaje sobre toda la cuenta y **Unir cuentas**. Están en Otros y se pueden colocar a la derecha desde Administración → Botones.
- **Fichaje**: el botón de la cabecera registra la entrada y la salida del usuario.
- Nuevos permisos: invitar, unir cuentas y gestionar clientes (Camarero no los recibe por defecto).
- 8 informes nuevos: Invitaciones, Alérgenos por producto, Comensales por centro de venta, Cancelaciones por usuario, Descuentos por usuario y tipo, Ventas a cliente, Productos vendidos a cada cliente y Control horario.
- **Corrección de la app de escritorio**: al extraer el ZIP descargado, Windows marcaba los archivos como «descargados de Internet» y bloqueaba la ventana, así que se abría el navegador. Ahora la aplicación quita esa marca de sus propios archivos al arrancar. Si la ventana no puede abrirse, el motivo queda en `desktop.log`, en la carpeta de datos.

## Novedades 0.23 · aplicación de escritorio y nuevo diseño

- TPV y Administración se abren como aplicación de escritorio en su propia ventana (Microsoft Edge WebView2, incluido en Windows 10/11), maximizada y sin barras de navegador. Cerrar la ventana o pulsar «Cerrar aplicación» detiene el proceso; ya no quedan servidores abiertos en segundo plano.
- Pantalla completa (modo quiosco) con el botón de la barra lateral o F11. `--fullscreen` abre el TPV directamente a pantalla completa; `--browser` mantiene la apertura en el navegador.
- Nuevo diseño visual: productos con color por categoría e inicial, categorías con punto de color en una fila deslizable, total más grande, acciones y botón Pagos destacados, mesas ocupadas en naranja con su importe y ventanas más claras.
- Modo oscuro para todo el programa con el botón de la luna; la preferencia se recuerda en el equipo. La impresión siempre sale en claro.
- La apertura de jornada propone 0 € y el teclado sustituye el valor al primer toque.

## Novedades 0.22 · venta y caja

- La cuenta ocupa toda la altura del área de venta. La calculadora permite operar, fijar la cantidad del próximo producto y cambiar unidades de una línea sin enviar ni pagos.
- Las acciones principales están a la derecha. Otros reúne cambiar mesa, cancelar ticket, imprimir, ingresos, gastos, retiradas, cuadre, informes X, cierre Z, historial, notas y último ticket.
- Administración → Botones permite arrastrar, ordenar con flechas o pasar acciones entre Derecha y Otros. Cada puesto conserva su distribución. Pagos y Otros permanecen accesibles en la zona principal.
- Administración → Jornadas y cierres permite consultar y reimprimir los informes guardados. Informes incorpora Movimientos de caja y Diario de cierres de caja.

## Calculadora, descuentos y peso

En Administración → Botones, selecciona el puesto y activa o desactiva «Mostrar calculadora». Al ocultarla la cuenta gana espacio; no borra descuentos ni pesos y no sustituye los permisos de usuario.

Selecciona una línea de la cuenta, calcula o teclea el valor y pulsa Dto % para un porcentaje o Dto €/ud para un importe **por unidad**. Quitar dto restaura el precio anterior al descuento. Reaplicar un descuento lo sustituye y no lo acumula sobre el precio ya rebajado. Las cuentas con cobros ya registrados no admiten estos cambios.

En Administración → Productos, activa «Vender por peso · precios por kilogramo». Todos los formatos de ese producto pasan a interpretarse como precios por KG. Al venderlo se pide el peso (0,250 = 250 g), con precisión de un gramo. Se registra una porción individual: el importe se redondea a céntimos antes de cobrar y los añadidos se cobran por porción. La calculadora puede cambiar el peso de una porción seleccionada mientras no se haya enviado a preparación. También funciona la venta al peso con la calculadora oculta, mediante el diálogo del producto.

Las unidades de los informes cuentan porciones, no kilogramos. Peso y descuento aparecen en la cuenta y el ticket; cocina recibe el peso sin precios. No hay descuento global de todo el ticket ni lectura de balanza conectada automáticamente a esta operación: el peso se introduce en el formulario o desde la calculadora.

## Apertura, arqueo y cierre operativo

Antes de vender se solicita el efectivo real de apertura, aunque sea 0 €. La jornada corresponde a la caja local compartida por estas dos aplicaciones; no hay sincronización entre cajas de distintos equipos.
Una jornada permanece abierta hasta cerrarla expresamente. Si queda abierta al cambiar de fecha, al entrar se avisa y se elige continuar el servicio nocturno o revisar/cerrar la jornada anterior.

El efectivo teórico es: fondo inicial + cobros en efectivo + propinas en efectivo + ingresos manuales − gastos − retiradas. El cambio entregado al cliente ya está descontado. Las tarjetas se registran aparte y las entradas/salidas manuales no se suman a las ventas. Para retirar propinas que estaban en el cajón, registra una retirada con su concepto.

El informe X consulta la jornada sin modificarla. Cuadre permite introducir el contado manualmente o calcularlo por monedas y billetes, y declarar opcionalmente el total del datáfono. Si existe una diferencia, se exige explicarla.
Cerrar jornada guarda un Z operativo con los importes, recuento, diferencia, movimientos y usuarios del cierre. No recalcula ese Z al consultarlo después. Las secciones adicionales se toman de la configuración del puesto al generar el informe; el cuadro mínimo de efectivo y diferencias siempre se conserva. No se puede cerrar mientras queden cuentas abiertas con productos o pagos. Las cuentas vacías se liberan al cerrar. Las operaciones repetidas de apertura, movimiento o cierre no se duplican.

Cancelar ticket conserva la cuenta y el motivo en el historial y libera su mesa. Solo admite cuentas abiertas sin cobros; las cuentas pagadas necesitan un procedimiento de devolución todavía pendiente. Si había preparación enviada, se exige permiso adicional y se indica que hay que avisar a cocina; no se retira una comanda ya impresa.

Se incorporan permisos independientes para apertura, consulta, movimientos, cierre y cancelación completa. Los administradores los tienen y el perfil Encargado inicial sin personalizar recibe los nuevos derechos. Los perfiles personalizados y Camarero no reciben derechos nuevos automáticamente.

Al actualizar, cierra las versiones anteriores antes de abrir 0.22. Los cobros históricos sin jornada no se asignan al nuevo fondo ni se vuelven a contar. Los datos y series existentes se conservan.

## Inicio
Ventas cerradas de hoy, semana (desde lunes), mes y año; cobros diferenciados; cuenta media; mesas ocupadas; cuentas pendientes; evolución frente al año anterior; cobros por método; ventas por categorías y centros; valoración del almacén manual actual, al inicio del mes y del año.
La venta se reconoce al cerrar la cuenta. Un pago parcial se reconoce en cobros al registrarlo; no cuenta como venta cerrada hasta finalizar la cuenta. Las cuentas divididas cerradas cuentan por separado.
No se calcula número de comensales ni margen comercial porque todavía no se registran los datos necesarios.

## Informes
Biblioteca por áreas con buscador. 44 informes disponibles con fechas y exportación CSV compatible con Excel. Las consultas de ventas recorren todo el histórico del intervalo, no solo las últimas 100 cuentas.
ALCANCE.md detalla el estado de cada informe. Los módulos pendientes no devuelven resultados ficticios.
Las agrupaciones por familia/categoría utilizan la clasificación actual de la carta. Los informes de usuario atribuyen las ventas a quien abrió la cuenta; los cobros conservan quien los registró.
El resumen de impuestos es orientativo, con IVA incluido y redondeo por tipo. No es una declaración ni un documento fiscal.

## Administración
Incluye los apartados identificados en las capturas, con diseño propio y estado visible.
Activos: empresa, series, configuración global, plantillas de ticket personalizables (formatos de papel, imágenes y opciones de contenido), productos, usuarios, creación de categorías/familias, centros/mesas, consultas de perfiles, impuestos, formas de pago, preparación y acceso al almacén manual. Consolidación de líneas, avisos de stock mínimo, motivos de cancelación, propinas, plantilla de comandas, resumen diario configurable y referencia interna de la serie de prueba actúan en el TPV. El resto de preferencias futuras queda guardado sin efecto operativo; consulta ALCANCE.md.
Los perfiles de usuario son editables. Los tipos de impuesto, métodos de pago y órdenes de preparación conservan los valores disponibles; todavía no hay un editor de esos valores personalizados.
Pendientes de implementación: locales independientes, otras plantillas, clientes, periodos de servicio, terminales en red, grupos mayores, menús, alérgenos, etiquetas, tarifas, promociones, descuentos y otras configuraciones señaladas en pantalla.

## Entradas de mercancía y almacén manual
Crea proveedores y artículos independientes del catálogo de venta. Registra recepciones por proveedor y referencia, salidas manuales o mermas. Admite cantidades positivas de hasta tres decimales y bloquea salidas superiores al saldo.
Cada movimiento registra un artículo; usa la misma referencia para las líneas de un albarán. Las operaciones quedan registradas y no hay aún editor de anulaciones de movimientos.
Las ventas del TPV NO descuentan este almacén automáticamente. Debes registrar todas las salidas manualmente. No hay aún recetas ni correspondencias entre artículos de almacén y formatos de venta.
Valoración: cantidad registrada multiplicada por el último coste de recepción disponible. No es coste medio ponderado ni margen de venta. Usa siempre el mismo criterio de impuestos al introducir costes; las compras no desglosan IVA en esta versión.

## TPV
Mantiene la venta táctil, selección de mesa o venta directa, acceso por usuario, formatos y añadidos, Preparar la comanda completa, Marchar la línea seleccionada, cambio de orden, mover cuenta y Pagos > Dividir cuenta por productos o importe.
La tarjeta se registra manualmente, no se conecta al datáfono. Preparar y Marchar envían a la pantalla de preparación local y, si hay rutas configuradas, también crean trabajos para las impresoras de cocina.

## Datos
Se mantienen en %LOCALAPPDATA%\Marchan2\marchan2.db. No se modifica Ágora. Una instalación nueva tiene carta y mesas de demostración. Las ventas simuladas de las capturas de prueba NO se incluyen en el ZIP.
Para copiar los datos, cierra ambas aplicaciones y copia toda la carpeta de datos. Cerrar la ventana detiene la aplicación.

## Pendiente fiscal
TicketBAI está solicitado y pendiente; NO se ha implementado firma, envío, registro ni homologación. Tampoco está lista la facturación comercial ni los documentos fiscales. Los tickets siguen siendo de demostración/no fiscales.

## Validación
120 pruebas automatizadas y 4 pruebas de calculadora, más pruebas de ambos ejecutables: sesiones, permisos, datos compartidos, informes, proveedores, recepciones, valoración, ventas, pagos parciales y reinicio.
Fuentes: Python, SQLite, pywebview y HTML/CSS/JS locales. El diseño está en web/theme.css (variables de color, modo oscuro y pantalla de venta).
Dependencias: python -m pip install -r requirements.txt
Ejecutar: python tpv.py / python admin.py (añade --browser para usar el navegador o --fullscreen para pantalla completa)
Pruebas: python -m unittest discover -s tests -v
Integración: python tests/check_dual_apps.py
Construir: python -m PyInstaller --noconfirm Marchan2_dual.spec
Ejecutables: python tests/check_dual_apps.py --frozen

## Repositorio y próximas actualizaciones
Repositorio oficial del proyecto: https://github.com/marchan2soporte/Marchan2Joselu.
Las actualizaciones de este trabajo se guardan aquí mediante commits, con su versión y cambios documentados. Las instrucciones persistentes están en AGENTS.md.
GitHub comprueba las pruebas en cada push. Los tags de versión (por ejemplo, v0.22) activan la construcción y publicación del ZIP de Windows. También puede construirse manualmente desde Actions > Windows release.
Los ejecutables se descargan desde Releases; el código fuente se mantiene en el repositorio. Conserva la carpeta _internal al extraer un paquete de Windows.
No se incluyen bases de datos, clientes, sesiones ni credenciales de los equipos de trabajo.

## Referencias de funcionamiento
Se han tomado como referencia conceptos de apertura, recuento y cierre propios de los TPV: [Arqueo Z de HIOPOS / ICGUniversity](https://newtraining.icguniversity.com/es/chapters/15/23/94/647/?sec=94) y [operaciones del manual oficial de Ágora](https://agorapos.com/manual/agora-retail/html/navigation.html). La interfaz y el código de esta ampliación son propios de Marchan2.
