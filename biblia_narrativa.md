# Biblia narrativa: La Fragmentación

## Alcance y reglas de canon

Este documento construye sobre el juego existente; no reemplaza sus ocho
mundos, sus habitantes, misiones, coleccionables, equipo, enemigos, roca,
cronistas, Niño, castillos ni modo de prueba.

**Contenido ya existente en el código:** ocho mapas, 80 coleccionables
definidos, misiones y encargos locales, el Niño como compañero, una roca
interactiva en el primer mundo, cronistas en los mundos 7 y 8, jefes regionales
genéricos en varios mundos, dos regiones finales/de prueba y ocho reliquias
equipables. La cantidad de NPC, cofres, enemigos y misiones visibles depende
de la semilla y de la generación del mapa.

**Implementado en esta fase:** la roca reacciona a la interacción 30; Niño
puede desaparecer temporalmente y regresar; el Bibliotecario aparece en los
mundos 2, 4, 6 y 8, avanza sus cuatro frases según el orden de encuentros y
desaparece tras la cuarta. La visita del Bibliotecario se guarda y no suma
progreso de misiones ni porcentaje.

**Propuesta narrativa, todavía no implementada:** Fragmentación como misterio
central; los reyes Blanco y Negro; diarios; fragmentos de corona; el
Comerciante Imposible; la puerta sin llave; más diálogos condicionales del
Niño; Azragor como personaje y jefe; finales alternativos. El conteo de la
roca ya alcanza 25 para habilitar el acceso temporal de prueba y 30 para
cerrarlo; la escena implementada preserva ambos umbrales.

**Secreto en implementación:** la Máscara Antigua ya existe como reliquia
épica, pero no es requisito del final secreto ni cuenta para misiones o
porcentaje. Se obtiene al hablar, en este orden y en una sola partida, con el
Cantero (mundo 1), Coral (mundo 3), Mara (mundo 6) y el Cronista del Castillo
(mundo 8). No hay pistas, mensajes ni indicador de progreso; el modo de prueba
admin puede mostrarla al otorgar todo el contenido.

Los términos marcados como **hipótesis** nunca se confirman como verdad
objetiva. El misterio no debe depender de que el jugador pase por alto un
diálogo obligatorio: cada pista importante tendrá varias vías opcionales de
hallazgo.

## 1. Cronología del lore

1. **Antes de los mapas.** Hay rastros de una geografía anterior a las ocho
   regiones. Ningún personaje fiable coincide en cuántas partes tenía. En los
   diarios se la llama *el Todo*, *la Casa*, *el Primer Mapa* o simplemente
   *antes*. No hay prueba concluyente de que fuera un mundo único.
2. **La Fragmentación.** Un acontecimiento separó o volvió a ordenar la
   realidad en ocho mundos reconocibles: Bosque Esmeralda, Desierto Dorado,
   Isla tropical, Montañas, Praderas, Ruinas antiguas, Mundo Distorsionado y
   Mundo del Ajedrez. La causa no se conoce. Algunos textos sugieren accidente;
   otros, una decisión deliberada.
3. **Los guardianes.** Criaturas y figuras de los castillos quedaron vinculadas
   a umbrales y regiones. Los guardianes de los mundos 2–6 protegen algo, pero
   el juego no confirma si lo hacen por voluntad propia, por magia o porque
   alguien les asignó ese papel.
4. **Las dos versiones del tablero.** En el Mundo del Ajedrez, dos reyes
   atribuyen la Fragmentación a bandos opuestos. Ambos conocen hechos
   verificables; ambos omiten datos. Ningún final declara ganador moral.
5. **La llegada del jugador.** El jugador despierta en el Bosque Esmeralda sin
   recordar una vida anterior. La misión inicial es vivir y ayudar: semillas,
   flores, objetos perdidos, aldeanos y amenazas. Lo extraordinario aparece
   primero como una broma.
6. **Los primeros ecos.** El Desierto y la Isla repiten símbolos del Bosque;
   en las Montañas y las Praderas aparecen objetos que no pertenecen a su
   época. Las Ruinas contienen rastros que parecen describir al jugador, pero
   con pronombres o nombres distintos.
7. **Los mundos que observan.** El Cronista de la Distorsión afirma que la
   realidad recuerda versiones que ya no existen. El Cronista del Castillo
   sostiene que solo hay ocho mundos. Más adelante admite que no siempre fue
   así.
8. **La sala final.** El jefe del Mundo Distorsionado y el Guardián del Mundo
   Final parecen enemigos, aunque ambos intentan impedir que el jugador fuerce
   un paso inestable. En el Mundo del Ajedrez, las declaraciones de los dos
   reyes sugieren que Azragor quizá no inició el desastre.
9. **La grieta.** Tras treinta conversaciones con la roca, su superficie se
   abre y aparece una fisura de luz. No se muestra qué hay al otro lado. La
   apertura puede ser una advertencia, una herida o una salida.
10. **Después del final.** El jugador puede cerrar el acceso y conservar los
    ocho mundos, abrir una salida imperfecta o descubrir un final secreto que
    prueba que el mapa tiene una capa ausente. Ninguna ruta entrega una
    explicación completa.

## 2. Historia principal

### Prólogo: lo que se puede recoger

El jugador llega al Bosque Esmeralda y conoce encargos sencillos: ayudar con
semillas, flores, madera, piedras y amenazas. Niño aparece como compañero
alegre, entusiasmado con cualquier cosa que pueda convertirse en merienda.
Junto al camino hay una roca gris. Los aldeanos se burlan de quien le habla.

La historia no anuncia la Fragmentación todavía. La primera rareza es que
algunos objetos coleccionables parecen fuera de lugar: una moneda que nadie
reconoce, una hoja que no corresponde a ningún árbol cercano o una piedra
marcada con un dibujo parecido a una casilla.

### Acto I: caminos que riman

En el Desierto Dorado, las misiones de agua, caravana, tormenta y cofres
presentan el tema de la memoria: los comerciantes recuerdan rutas distintas
para el mismo camino. Su guardián regional suelta, antes de caer:

> «No protejo el desierto. Protejo lo que el desierto tapa.»

En la Isla tropical, las burbujas, la niebla, el camino hundido y las historias
del mercader repiten marcas halladas en el desierto. El guardián del pantano
parece reconocer a Niño. Cuando se le pregunta por qué, ataca o calla: no
explica.

Las Montañas ofrecen ecos, rutas y nieve. Una pared devuelve una voz que no es
la del grupo. En las Praderas, las piezas de ajedrez aparecen como objetos
coleccionables antes de que el jugador conozca el tablero. Una de las misiones
describe un movimiento de una pieza que nadie vio hacer.

### Acto II: ruinas de una historia incompleta

Las Ruinas antiguas y el Guardián del Árbol ponen el primer nombre en disputa:
*La Fragmentación*. Ada, Mara, Dora o el NPC oculto pueden encontrar letras
debajo del polvo. No forman una explicación, solo frases:

> «…ocho nombres en el registro.»
>
> «…el noveno renglón fue raspado.»
>
> «No restaurar el original sin preguntar quién lo pidió.»

El jugador encuentra por primera vez al Bibliotecario, leyendo un libro sin
título: «No todavía.» El personaje puede desaparecer al salir de la pantalla.
En encuentros posteriores sus frases avanzan, pero nunca responde quién es ni
qué significa “recordar”.

### Acto III: la Distorsión

El Mundo Distorsionado no es una versión malvada del mundo: es una región en
la que coexisten detalles incompatibles. Sus coleccionables —el Cubo extraño,
la Piedra invertida, el Fragmento temporal y el Objeto sin nombre— pueden ser
errores, restos o herramientas.

El Cronista de la Distorsión habla en presente, pasado y futuro sin transición.
Advierte que cada combate contra el Señor del castillo repite un intento
anterior, aunque no asegura que el jugador lo haya vivido. La misión *La
Realidad Rota* registra anomalías, pero nunca las etiqueta como “verdad”.

Antes del enfrentamiento, el jefe dice:

> «No eres el primero en llegar hasta aquí.»
>
> «Eso no significa que haya habido otros.»

La segunda frase contradice la primera; no se indica cuál es la mentira.

### Acto IV: el tablero

El Mundo del Ajedrez contiene los sellos, la llave, el castillo, sus
guardianes, el salón y el Guardián del Mundo Final. Los reyes Blanco y Negro
son NPC nuevos opcionales, no reemplazan al Cronista del Castillo.

El Rey Blanco defiende que separar los mundos evitó una catástrofe. El Rey
Negro asegura que alguien usó esa justificación para borrar un mundo. Los dos
presentan pruebas parciales y ambos llaman “traición” a la postura del otro.

El Cronista del Castillo afirma:

> «Hubo ocho mundos.»

Si el jugador vuelve después de hallar diarios:

> «Quedan ocho mundos.»

Con más pistas:

> «No siempre fueron ocho. No me preguntes cuál de esas frases escribí
> primero.»

### Clímax: Azragor

En una sala previa al jefe, el jugador puede prepararse, leer marcas y
encontrar señales de que los guardianes no intentaban alimentar al villano,
sino mantener sellado el paso. En la entrada, Azragor dice:

> «Pensé que llegarías antes.»

Si el jugador llegó sin diarios:

> «¿Antes de qué?»
>
> «Exacto.»

Si encontró varias páginas:

> «Has leído versiones de mí que yo no recuerdo haber escrito.»

Azragor es poderoso y trágico, no un villano que disfruta hacer daño. Sus
ataques son intentos de detener al jugador y la grieta a la vez. En las fases,
no se hace explícito si la energía que lo consume es suya, del castillo o del
otro lado del sello.

Al vencerlo, el jugador puede escoger:

- **Cerrar el sello:** final normal. Los mundos siguen separados. El Cronista
  dice que el reino está a salvo; Niño pregunta por qué el mapa tiene una
  sombra más.
- **Conservar la grieta abierta, pero estabilizada:** final bueno. Se salvan
  Azragor y los guardianes supervivientes; las regiones no se fusionan. Una
  nueva puerta aparece en el mapa, cerrada y sin explicación.
- **Reunir los indicios opcionales:** final secreto, *El margen que falta*.
  El jugador ve un noveno renglón vacío en un libro. No se muestra un noveno
  mapa. La roca pronuncia una de sus líneas y luego la niega.

## 3. Historia oculta y la mentira de la roca

Los coleccionables comunes funcionan como testimonios materiales, no solo
recursos. La Moneda antigua puede coincidir con una fecha de un diario; el
Fragmento de ruina tiene la misma marca que el Núcleo del mundo; las piezas de
ajedrez llevan desgaste como si hubieran estado enterradas en las Ruinas. Cada
coincidencia admite una explicación normal.

La roca tiene varias frases posibles. El conjunto debe escribirse de modo que
una línea sea objetivamente falsa según algún registro, pero ningún sistema
señala cuál. No registrar ni mostrar una solución en el diario:

1. «Hoy llegaste tarde.»
2. «Ya hablaste conmigo antes.»
3. «El castillo no estaba aquí ayer.»
4. «El niño tiene frío.»
5. «Hubo nueve.»
6. «No recuerdo tu nombre.»
7. «Nadie me ha movido.»

Solo una de esas afirmaciones es la mentira intencional del diseño; la lista no
identifica cuál. El resto puede ser verdad, verdad en otra versión o verdad
desde el punto de vista de la roca. La roca no confirma que sea consciente.

## 4. Niño

Niño conserva su humor y sus interacciones útiles. El contraste hace que las
frases raras tengan más efecto; no debe volverse solemne constantemente.

### Diálogos de confianza creciente

- «Ya estuvimos aquí.» — al entrar en un sitio por primera vez.
- «¿Por qué esa estatua tiene mi altura? Yo soy más alto cuando salto.»
- «El cronista me preguntó si todavía me llamaba igual.»
- «No te preocupes, no me perdí. Solo estaba en otro lado.»
- «¿Me guardas esto?» Si se revisa el inventario, no hay objeto.
- «Cuando seas grande, ¿vas a acordarte de mí?» Después se ríe y cambia de
  tema.

### Desapariciones pequeñas (evento base implementado)

Tras un intervalo aleatorio de 90–180 segundos, el sprite de Niño desaparece
durante unos segundos. No hay daño ni pérdida de inventario, y el evento no
registra misiones ni progreso:

> «¿Desaparecí? No. ¿Ya viste ese árbol?»

Al volver aparece en el mismo sitio y cambia de tema. El contador y el tiempo
restante se conservan al guardar y cargar.

No repetir seguido. En una segunda partida, un diálogo adicional:

> «Esta vez tardaste menos en encontrarme.»

No se afirma que exista viaje temporal, clonación ni una versión anterior del
jugador.

## 5. Azragor y el jefe final

### Función narrativa

Azragor es el nombre que los reyes y algunos diarios dan al guardián final.
El código actual todavía llama a los jefes del mundo 7 «Señor del castillo» y
del 8 «Guardián del Mundo Final»; el cambio de identidad y los diálogos son
trabajo futuro. La propuesta sitúa el encuentro de Azragor en el castillo del
Mundo del Ajedrez, después de las pruebas y sellos actuales.

### Tres fases propuestas

1. **El Umbral.** Ataques medidos, desplazamientos y golpes de área que
   telegráfica el peligro. Azragor pide al jugador que se detenga.
2. **La versión escrita.** Invoca sombras de guardianes ya vencidos. No son
   sus almas confirmadas: tienen nombres o sprites ligeramente incorrectos.
   Sus diálogos citan frases de NPC que el jugador pudo no conocer.
3. **El margen.** El escenario pierde por momentos el patrón del tablero. Su
   barra cambia de nombre entre «Azragor», «Guardián» y «—». Al terminar, la
   música deja un compás vacío y se ofrece la elección final.

### Diálogo dinámico

- Al comenzar: «Pensé que llegarías antes.»
- Si el jugador lleva reliquia: «Eso no estaba contigo la primera vez.»
- Si lleva el Corazón de Fénix: «No vuelvas a usarlo aquí.» No explicar por
  qué.
- En fase dos: «No los invoqué. Los recordé mal.»
- Al quedar poca vida: «Si me vences, no sabrás a quién has liberado.»
- Victoria: «¿Cuál de nosotros llegó tarde?»

## 6. Bibliotecario y Noveno Mundo

El Bibliotecario aparece como el mismo personaje en los mundos 2, 4, 6 y 8.
El juego conserva un solo estado de encuentros para toda la partida, aunque
cada mundo tiene su propia aparición. Lleva un pequeño libro visible; el
encuentro es opcional y no cuenta para misiones ni porcentaje:

1. Primera aparición: «No todavía.»
2. Segundo encuentro: «Aún no.»
3. Tercer encuentro: «Ya casi.»
4. Cuarto encuentro: «Ya lo recuerdas.»

La secuencia avanza según el orden en que el jugador lo encuentra, no por el
mundo donde aparece. El avance se conserva al guardar; tras la cuarta frase,
desaparece de sus cuatro apariciones. No está implementado que reaparezca en
una segunda partida ni la frase:

> «Esta edición tiene menos páginas.»

El Noveno Mundo no se representa como nivel ni se añade a la selección de
mundos. Existe únicamente como hueco en índices, mapas y relatos. Posibles
pistas: una página que numera los mundos 1, 2, 3, 4, 5, 6, 8; una inscripción
que dice «el nueve no es un lugar»; un dibujo con nueve puertas y ocho
sombras. Ninguna pista prueba que el mundo existiera físicamente.

## 7. Corona incompleta, diarios y objetos secretos

### Corona de los Ocho Márgenes

Reliquia narrativa nueva, no equipable hasta reunir sus piezas. Ocho
fragmentos, uno oculto en cada mundo; nunca son recompensa explícita de
misión. Se obtienen explorando bordes de mapa, casas, cofres opcionales,
formaciones de ruinas y escenas de Niño. La interfaz los registra como
«fragmento sin identificar», no menciona una corona.

Al unirlos se crea la **Corona Incompleta**. Aunque el nombre sugiere que falta
una pieza, no se muestra una ranura vacía ni se explica qué falta. El objeto
permite leer una marca adicional en cada cronista y es uno de los requisitos
del final secreto. No hace que la corona sea solución universal.

### Páginas del diario

Ocho páginas ocultas, sin orden de colección impuesto. El diario presenta
cada una tal cual se encontró; al reunir tres, permite ordenarlas por tinta,
rotura o referencias, sin dar un orden canónico.

Extractos:

- «Día 8: el mapa vuelve a tener ocho nombres.»
- «Día 2: alguien añadió un camino que no recuerdo haber dibujado.»
- «Día 6: el niño dice que ayer fue martes. No existe martes en este
  calendario.»
- «Día 1: si la puerta responde, no digas quién llamó.»
- «Día 9: arrancaré esta página para que no cuente como prueba.»
- «Día 4: Azragor pidió que no lo llamáramos así.»
- «Día 3: la roca dice que nunca ha mentido.»
- «Día 5: el rey negro firmó con mi mano.»

Las páginas deben atribuirse a una persona con iniciales ilegibles. No
confirmar que el autor sea el héroe, Azragor o el Bibliotecario.

### Comerciante Imposible

Encuentro aleatorio y opcional, con inventario de una sola visita por partida.
No roba, no bloquea progreso y sus productos no son necesarios para terminar.

- Piedra con etiqueta «Piedra normal»: no tiene efecto.
- Mapa de un lugar que no existe: dibuja un área vacía.
- Botón de repuesto: objeto inútil sin uso conocido.
- Taza que conserva el último diálogo oído: al usarla, repite una frase
  reciente de un NPC.
- Hilo rojo sin principio: objeto clave que reacciona cerca de la puerta.
- «Recibo de devolución»: su fecha es de mañana.

Algunos objetos pueden habilitar pistas y el secreto de la puerta; nunca deben
ser requisito del final principal.

## 8. Puerta sin llave y Reyes del Ajedrez

### Puerta sin llave

Una estructura gigantesca, visible desde un camino de un mundo temprano, no
interactiva y sin marcador. No lleva cerradura, marco o bisagras reconocibles.
En mundos posteriores aparecen dibujos que se parecen, pero no se afirma que
sean la misma puerta. Si el jugador trae el hilo rojo del comerciante, cambia
solo un píxel de iluminación o reproduce un sonido; no se abre.

### Rey Blanco

> «La separación fue un sacrificio. Si todos los fragmentos se reúnen, los
> que viven en ellos podrían dejar de ser distintos.»

Parece sincero. Sus pruebas son sellos conservados y testimonios de
guardianes.

### Rey Negro

> «La separación fue una sentencia. Nos llamaron piezas para que nadie
> preguntara quién movía el tablero.»

También parece sincero. Sus pruebas son páginas arrancadas y rutas borradas.

Si el jugador confronta a uno con la evidencia del otro, ambos contestan:

> «Eso no demuestra que el otro mienta.»

Ninguna elección convierte uno en malvado; ambos pueden desbloquear diálogo,
pero no cambian el jefe ni determinan un “bando correcto”.

## 9. Diálogos de los Cronistas

### Cronista de la Distorsión

- Primera visita: «Hubo ocho mundos.»
- Tras el primer jefe regional: «Ocho nombres. No dije ocho lugares.»
- Tras encontrar diario: «La página que buscas no está perdida. Está en el
  orden equivocado.»
- Con corona reunida: «No la uses para recordar. Se parece demasiado a
  obedecer.»
- Antes del jefe: «Si te digo que ya ganaste, ¿te detendrás?»

### Cronista del Castillo

- Primera visita: «Quedan ocho mundos.»
- Tras visitar el mundo 7: «Ese no cuenta. O cuenta dos veces.»
- Tras encontrar diario: «No siempre fueron ocho.»
- Si se le pregunta quién lo escribió: «Yo solo copio lo que queda legible.»
- Después del final: «El registro está completo.» Pausa. «Por ahora.»

Las líneas deben desbloquearse por progreso, pero no presentar ninguna como
exposición obligatoria. Los cronistas no comparten exactamente las mismas
palabras ni ofrecen una escena que los reconcilie.

## 10. Cinemáticas jugables

No usar vídeo. Todas son interrumpibles o saltables después de la primera
visualización; guardan el evento visto para evitar repetirlo accidentalmente.

1. **Prólogo (10–15 s):** fade desde negro, música del Bosque, jugador aparece
   junto al camino; Niño entra corriendo desde fuera de cámara y la roca ya
   está en escena.
2. **Cuarto encuentro con Bibliotecario (breve):** tras decir «Ya lo
   recuerdas», desaparece de sus cuatro apariciones. No hay fundido ni
   explicación; el gesto visual de desaparición aún no está implementado.
3. **Desaparición de Niño (10–12 s):** el sonido del ambiente baja; el sprite
   falta. Niño reaparece detrás del jugador con una frase cotidiana. No
   sacudir pantalla ni infligir daño.
4. **Roca, interacción 30 (15 s, implementada):** bloquear movimiento e
   interacciones; cortar la música a silencio; sacudir brevemente la cámara;
   revelar una grieta azul luminosa sobre la roca. La escena ofrece frases
   ambiguas, no una explicación, y conserva el cierre del acceso temporal de
   prueba. El estado de la grieta y el evento visto se guardan.
5. **Azragor (25–35 s):** paneo o fundido a la sala, antorchas/luz por capas,
   pasos del jugador, música que se corta antes de la frase «Pensé que
   llegarías antes». Control vuelve al jugador.
6. **Cambio de fase (10–15 s):** sprite/iluminación, patrón del escenario y
   título de la barra cambian; Azragor habla en movimiento, no se queda
   inmóvil escuchando un monólogo.
7. **Final (20–35 s):** reacción del mundo con una transición de color y
   diálogo del compañero. Termina con una imagen de camino/puerta, no con una
   explicación de la Fragmentación.

## 11. Nuevas misiones y eventos narrativos

No se añade una misión llamada “buscar la corona”; sus fragmentos son
descubrimientos opcionales. Misiones principales existentes siguen siendo
encargos y objetivos de región; las siguientes propuestas pueden registrarse
como secretos opcionales:

| ID propuesto | Desencadenante | Objetivo / contenido |
|---|---|---|
| `eco_de_papel` | Hallar una página en Ruinas | Comparar dos líneas contradictorias del diario. No exige decidir quién miente. |
| `una_silla_vacia` | Niño desaparece por primera vez | Volver al sitio donde estaba. Recompensa: frase exclusiva, no objeto obligatorio. |
| `la_pieza_que_falta` | Hallar una pieza de ajedrez fuera del Mundo 8 | Encontrar otra pieza con la misma marca en una región distinta. |
| `registro_incompleto` | Hablar con ambos cronistas | Escuchar las dos versiones. Se completa aunque se crea a uno u otro. |
| `visita_de_cortesia` | Comerciante Imposible aparece | Comprar o rechazar algo; ambas opciones guardan un recuerdo distinto. |
| `sin_cerradura` | Inspeccionar la puerta desde dos regiones | El jugador registra que la ha visto, pero el diario no le asigna teoría. |
| `la_cuenta_de_la_roca` | Interactuar con la roca | Mantiene el progreso ya existente y culmina en 30 con su escena. |
| `lo_que_no_se_mapea` | Completar secretos de la Distorsión | Acercarse a una anomalía final. No muestra un mapa nuevo. |
| `margen_en_blanco` | Requisitos del final secreto | Leer el noveno renglón vacío y escoger qué hacer con la grieta. |

Los títulos y descripciones no deben revelar que una pista pertenece a la
Corona ni al Noveno Mundo.

## 12. Nuevos NPC, objetos y coleccionables

### NPC propuestos

- **Bibliotecario:** implementado en cuatro mundos; sigue pendiente cualquier
  aparición o diálogo exclusivo de una segunda partida.
- **Rey Blanco** y **Rey Negro:** dos personajes opcionales del Mundo del
  Ajedrez con diálogos y pruebas incompatibles.
- **Comerciante Imposible:** aparición rara, temporal, sin rol de progresión
  obligatoria.
- **Azragor:** personaje del encuentro final; puede ser un jefe, pero no se
  añade como aldeano en el mapa principal.

### Objetos propuestos

- Corona Incompleta: reliquia narrativa que se obtiene al reunir ocho piezas.
- Ocho fragmentos sin identificar: nombres neutrales hasta unirlos.
- Ocho páginas del diario: objetos narrativos sin bonificación de combate.
- Hilo rojo sin principio: producto del comerciante; reacciona cerca de la
  puerta sin abrirla.
- Taza de ecos, recibo de devolución, botón de repuesto y mapa imposible:
  botín opcional, principalmente cómico o ambiguo.

### Uso de coleccionables existentes

La historia incorpora los 80 objetos ya definidos como pistas locales, sin
exigir que todos sean “reliquias antiguas”. Los objetos que mejor sirven de
ecos entre mundos son: Piedra brillante, Moneda antigua, Fragmento de ruina,
Cristal de hielo, piezas de ajedrez, Piedra ancestral, Fragmento temporal,
Corona rota, Llave del castillo y Núcleo del mundo. Cada uno recibe, como
máximo, una descripción añadida o una variación opcional de diálogo; evitar
reescribir las tablas de botín como si fueran canon histórico.

## 13. Rejugabilidad y finales

La historia está escrita para sostener una segunda partida, pero el juego
actual no tiene todavía un sistema narrativo completo de Nueva Partida+.
Propuesta de datos persistentes: `numero_partidas`, `eventos_lore_vistos`,
`bibliotecario_encuentros`, `paginas_diario`, `fragmentos_corona`,
`secretos_distorsion`, `reliquias_obtenidas` y `final_visto`. Mantenerlos
separados del modo de prueba y de la partida normal.

- **Final normal — El sello:** derrotar al jefe y cerrar el paso. Se conserva
  el reino conocido; queda una pregunta nueva.
- **Final bueno — El umbral:** encontrar pruebas suficientes y estabilizar
  Azragor/la grieta sin fusionar las regiones. No requiere todos los secretos.
- **Final secreto — El margen que falta:** roca en 30, las siete reliquias
  míticas reunidas, ocho páginas, ocho fragmentos, cuatro encuentros del
  Bibliotecario y secretos principales de la Distorsión, todo en una sola
  partida. La Máscara Antigua es opcional y no cuenta para este final. No
  requiere creer a un rey ni comprar al comerciante.

Los requisitos de este final se reúnen en una sola ejecución; no hay progreso
meta entre partidas. La máscara es un secreto independiente, extremadamente
difícil y sin avisos ni contadores durante la búsqueda. Tras encontrarla sí
aparece normalmente en el inventario y en la pestaña de reliquias. Su secuencia
no registra objetivos de misión ni altera el porcentaje de finalización.

En una segunda partida:

- Niño puede reconocer un lugar antes de que se presente.
- El Bibliotecario cambia una palabra de su primera frase.
- El Cronista del Castillo dice «Otra vez» y luego lo niega.
- Un fragmento de diario está en un sitio distinto, pero no se duplica la
  recompensa.
- La roca puede elegir otra de sus frases ambiguas.

Ninguna línea debe confirmar que la partida anterior ocurrió literalmente.

## 14. Misterios deliberadamente abiertos

1. ¿La Fragmentación separó un mundo o creó ocho identidades nuevas?
2. ¿El Noveno Mundo fue destruido, censurado, nunca construido o solo es una
   casilla vacía en un registro?
3. ¿La única mentira de la roca es una frase falsa, una broma o una frase
   pronunciada en otra versión?
4. ¿Niño recuerda otras partidas, sueña, repite un ciclo o solo hace bromas?
5. ¿Quién escribió el diario y por qué la página nueve está vacía?
6. ¿Azragor fue su nombre, el nombre de un cargo o el nombre que le dieron sus
   enemigos?
7. ¿Los dos reyes vieron versiones distintas o manipulan la misma historia?
8. ¿El Bibliotecario aparece en distintos lugares o el jugador se encuentra
   con varias personas idénticas?
9. ¿La puerta sin llave conduce a un lugar, a una fecha o a una idea?
10. ¿La roca abrió una salida o cerró algo que estaba intentando entrar?

## 15. Integración recomendada en el proyecto

Estado y orden de implementación por fases:

1. **Implementado:** guardado v6 compatible con partidas v1–v5; persiste la
   secuencia oculta de la máscara y el estado de la roca.
2. Integrar diálogos condicionales de roca, Niño y cronistas con mensajes y
   eventos ya disponibles.
3. Usar los secretos/objetos ocultos existentes para colocar páginas y
   fragmentos con IDs persistentes.
4. **Implementado parcialmente:** apariciones del Bibliotecario en cuatro
   mundos con diálogos y progreso persistente; faltan el Comerciante Imposible
   y los reyes con aparición controlada por semilla y progreso.
5. **Implementado:** escena de 15 segundos al llegar a 30 interacciones con la
   roca; mantiene el acceso de prueba de 25 y su cierre en 30.
6. Separar el jefe final actual en fases y sustituir sus textos visibles por
   Azragor sin romper IDs de jefe, misiones o recompensas del guardado.
7. Implementar elecciones y finales; validar el requisito exacto del final
   secreto y permitir accesibilidad sin objetos aleatorios obligatorios.
8. Añadir condiciones de segunda partida solo cuando exista un contador de
   partidas fiable y probado.

Los nombres de IDs existentes deben conservarse al cambiar nombres mostrados,
para que partidas guardadas y progreso de misiones sigan siendo compatibles.
