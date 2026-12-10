# Claude Ship · Presentación de producto

**Formato** Short vertical 9:16 de 61,53 segundos. Voz de Carlos Chao con dirección cubana y conversacional. Subtítulos sincronizados.

**Idea** Mostrar qué se atasca entre abrir un PR y dejarlo listo para integrar. El mismo panel acompaña la revisión y la corrección. Luego se abre para mostrar dos decisiones de la política de ejemplo.

## Dirección visual

Marfil para presentar cada función, carbón para ver el cambio de código y terracota para destacar lo que requiere atención. El color salvia aparece cuando una comprobación pasa. La paleta sigue la identidad de Anthropic y el panel de PR se dibuja para este Short.

Un panel ocupa el centro y cambia de estado al ritmo de la voz. Los avisos entran de uno en uno. Al acercarnos a la línea del bug, la acción se lee en dos pasos. La API pide esperar y el cliente llama enseguida. `HTTP 429` y `Retry-After` aparecen como detalle técnico al pie. La corrección añade una pausa visible antes de que la solicitud vuelva a salir.

El recorrido se reconoce por el mismo borde del panel. La política lo divide en dos ramas de igual tamaño. Los estados aparecen con texto y señal visual. La disponibilidad y los subtítulos tienen su espacio dentro de la zona segura vertical. PR Steward y Claude Approvals llevan una nota «Beta» junto a su nombre.

## Guion

| Tiempo | Locución | Texto en pantalla y acción |
|---|---|---|
| 00:00–00:02.60 | Anthropic le hizo release a Claude Ship. | Sobre terracota, «Anthropic» y «Claude Ship» presentan el producto. Aparece el panel «Pull requests en GitHub» con las tres acciones. |
| 00:02.60–00:09.90 | Abres un PR. Falla una prueba, hay un conflicto entre ramas y falta un visto bueno. Ahí entra Claude Ship. | El PR abre grande. Entran «Prueba fallida», «Conflicto con main» y «Falta aprobación». El panel se aparta y aparece «Claude Ship», con «Revisa · Corrige · Aplica tu política». |
| 00:09.90–00:17.50 | Code Review te señala la línea del bug. En la demo de Anthropic, la API pide que esperes. El cliente vuelve a llamar de inmediato. | «Code Review» con «Detecta el bug». Un mensaje de la API dice «Espera antes de reintentar». En la misma línea de tiempo aparece inmediatamente «El cliente vuelve a llamar». Abajo quedan «Demo de Anthropic» y `HTTP 429 · Retry-After`. |
| 00:17.50–00:28.57 | PR Steward hace que el cliente espere antes de reintentar, actualiza la prueba y sube un commit. También intenta arreglar checks fallidos, conflictos entre ramas y cambios que pide un revisor. | «PR Steward» con «Sube la corrección». El diff cambia «Llama de inmediato» por «Espera y reintenta». La solicitud se detiene brevemente antes de salir. Se confirma el commit y los checks pasan a verde. Entran «Checks fallidos», «Conflictos de ramas» y «Cambios pedidos». |
| 00:28.57–00:39.43 | Claude Approvals sigue las reglas de tu repositorio. En el ejemplo de Anthropic, Claude puede aprobar un cambio de documentación si pasa la revisión. En facturación, hacen falta dos personas. | «Claude Approvals» con «Aplica tus reglas». `.claude/approvals.yml` abre dos ramas. «Documentación → Claude puede aprobar» y «Facturación → 2 revisores humanos». Bajo documentación, «Si pasa Code Review». |
| 00:39.43–00:47.37 | El equipo de Claude Code lo usó para aclarar la documentación de Analytics API. Una persona dio el visto bueno y el cambio entró esa noche. | «Caso de Anthropic · Analytics API». Una tarjeta de caso muestra «PR abierto», «Visto bueno humano» y «Integrado esa noche». El visto bueno ocupa el centro del plano. |
| 00:47.37–00:54.23 | Si usas Claude Code, escribe barra ship. Claude abre tu PR, revisa tus cambios y trabaja en los fallos. | Se escribe `/ship` en una terminal compacta. Tres líneas aparecen al ritmo de la voz: «Abre el PR», «Revisa los cambios», «Trabaja en los fallos». La tarjeta indica «Equipos con Claude Team o Enterprise · GitHub». |
| 00:54.23–01:01.53 | Yo empezaría en un repo, en modo observación. Ves qué decidiría Claude mientras tu equipo sigue revisando. | El panel de política cambia a «Modo observación». Se lee «Claude muestra qué decidiría» y se mantiene a la vista «Tu equipo sigue revisando». Firma de El Frontend. |

## Beats y fotogramas clave

- **00:01.40** Claude Ship y el nombre de Anthropic ocupan la apertura. El panel de pull requests se completa con las tres acciones.
- **00:08.90** El PR muestra los tres avisos y la rama de `main` dibujada. La placa «Claude Ship» acaba de entrar sobre marfil y terracota.
- **00:16.35** La respuesta de la API pide esperar. La solicitud del cliente sale pegada a la respuesta y deja a la vista el bug. `HTTP 429 · Retry-After` queda al pie.
- **00:27.45** PR Steward ocupa el plano. El antes y el después se ven como un diff. La pausa ahora tiene espacio en la línea de tiempo y los checks pasan a salvia.
- **00:37.90** `.claude/approvals.yml` divide la pantalla en dos rutas. La de documentación llega a Claude bajo la condición de Code Review. La de facturación llega a dos revisores.

## Fuentes de producción

- Lanzamiento, resultados de los tres agentes, ejemplo de la corrección del cliente API y caso de Analytics API. [Anuncio de Anthropic](https://claude.com/resources/articles/introducing-claude-ship).
- El material de la demo indica que el cliente omitía la espera si `Retry-After` llegaba como fecha o faltaba. PR Steward agregó soporte para fecha y segundos, usó espera exponencial cuando faltaba el campo y actualizó la prueba. [Demo de PR Steward](https://assets.claude.com/c6832086d36407567641b1b4de4d705f79ef3fca.png), [alcance de PR Steward](https://code.claude.com/docs/en/pr-steward).
- Las decisiones de documentación y facturación se basan en la política ilustrativa del anuncio. Son reglas de ese ejemplo. En observación, Approvals informa qué decidiría. [Política publicada](https://assets.claude.com/6beae6085c1dc6bb43a62e6acf1f5563a14f4238.png), [Claude Approvals](https://code.claude.com/docs/en/approvals), [modo observación](https://claude.com/product/claude-ship).
- `/ship` prepara el PR desde Claude Code. El merge depende de los permisos y reglas del repositorio. PR Steward y Approvals están en beta para organizaciones con planes Claude Team o Enterprise que usan GitHub. [Comando `/ship`](https://code.claude.com/docs/en/ship-command), [disponibilidad](https://code.claude.com/docs/en/claude-ship#plans-and-billing).
