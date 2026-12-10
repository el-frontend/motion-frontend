# Brief — claude-ship

- **Estilo** Anthropic Editorial, según `frame.md`.
- **Formato** Vertical 9:16, 1080 × 1920, para YouTube Shorts e Instagram Reels.
- **Duración final** 61,53 segundos. La apertura de 2,60 segundos presenta el lanzamiento y da paso a la locución del PR.
- **Idioma** Español.
- **Voz en off** Carlos Chao, su clon de voz de ElevenLabs (`eleven_v4`), con dirección cubana y conversacional. Subtítulos por frase sincronizados con la locución.
- **Música** Sin música de fondo.

## Idea
Abrir con el lanzamiento de Claude Ship y pasar a un PR que se atasca. Mostrar qué resuelve cada agente, cómo se entra con `/ship` y por qué probar primero Approvals en modo observación. Explicar el ejemplo de la API mediante qué hace el cliente antes y después del arreglo.

## Audiencia y objetivo
Desarrolladores y equipos que usan GitHub. Quien vea el Short debe poder distinguir una revisión, un commit de corrección y una aprobación de política.

## Mensaje clave
Claude Ship detecta problemas, ayuda a corregirlos y aplica las reglas de aprobación que define el equipo.

## Hechos / datos verificados
- Anthropic presentó Claude Ship el 23 de noviembre de 2026. Está disponible para organizaciones con Claude Team o Enterprise que usan repositorios en GitHub. Code Review ya está disponible de forma general. PR Steward y Claude Approvals están en beta pública. [Anuncio de Anthropic](https://claude.com/resources/articles/introducing-claude-ship), [documentación de Claude Ship](https://code.claude.com/docs/en/claude-ship).
- Code Review deja hallazgos en el PR. PR Steward intenta resolver fallos de CI, conflictos de merge y comentarios de revisión. Puede subir commits con sus correcciones. En la demo del cliente API, Code Review detectó que `Retry-After` podía llegar como fecha o faltar. PR Steward confirmó el hallazgo, corrigió la lógica de espera y actualizó la prueba. Los checks aparecen en verde después del cambio. [Documentación de PR Steward](https://code.claude.com/docs/en/pr-steward), [captura oficial de la demo](https://assets.claude.com/c6832086d36407567641b1b4de4d705f79ef3fca.png).
- Claude Approvals aplica `.claude/approvals.yml`. En la política de ejemplo del anuncio, Claude puede aprobar cambios en `docs/**` cuando Code Review pasa. Para facturación, la regla pide dos personas ajenas a la autoría, incluida una del equipo de pagos. La captura de aprobación ilustra la corrección de enlaces rotos en una guía. [Documentación de Approvals](https://code.claude.com/docs/en/approvals), [política del anuncio](https://assets.claude.com/6beae6085c1dc6bb43a62e6acf1f5563a14f4238.png), [captura de aprobación](https://assets.claude.com/635a1675ea125007f1d5f686db25959d8485d5fc.png).
- En el caso interno, la documentación de Analytics API daba a entender que una clave de administrador podía consultar uso de Pro y Team. Claude Tag abrió un PR para aclararlo. Code Review no marcó nada bloqueante, una persona revisó la documentación y aprobó, Claude Approvals pasó y el cambio se integró esa misma tarde-noche. [Caso del equipo de Claude Code](https://claude.com/resources/articles/introducing-claude-ship#how-the-claude-code-team-ships).
- En modo observación, Claude Approvals muestra qué dictaría la política. La página de producto indica que en ese modo publica la decisión sin aprobar. Anthropic recomienda empezar en un repositorio. El cierre expresa la recomendación editorial del usuario de mantener la revisión humana. [Página de producto](https://claude.com/product/claude-ship), [documentación de Claude Ship](https://code.claude.com/docs/en/claude-ship).
- `/ship` en Claude Code puede abrir el PR, revisar los cambios y trabajar en fallos y feedback. La integración sigue los permisos y reglas del repositorio. [Comando `/ship`](https://code.claude.com/docs/en/ship-command).

## Assets
Paneles originales en español basados en las capturas oficiales y en el relato del caso interno. El storyboard aprobado está en `storyboard-v2.png` y el guion de montaje en `script.md`.

## Restricciones
Firma discreta de El Frontend. Atribuir la demo y el caso interno a Anthropic. Reservar el 14 % superior y el 20 % inferior para la interfaz de las plataformas, además de dejar margen a la derecha. Mantener el gancho y las decisiones principales legibles sin audio.
