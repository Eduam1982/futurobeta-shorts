# Estilo aprobado el 26 dic 2026 para los videos nuevos (Video 04 largo, Video 05 largo y Shorts siguientes).
# Uso en un módulo nuevo de escenas:
#     from estilo_v6 import *        # en vez de: from v05s_cine import *
#     ... escenas ...
#     ShortV6(escenas, dur, archivo, hud).render()
# Qué hace:
#   1) Personaje v2 (characters_v2): ojos con brillo, cejas, nariz, orejas, sudadera con capucha,
#      brazos con codo, tenis y sombreado. Reemplaza characters.person en todos los módulos cargados.
#   2) Acabado (acabado): sombra de contacto, contorno y luz de borde en el personaje, y por cuadro
#      color de cine (curva cálida/fría), brillo suave en las luces, viñeta y grano fino.
#   El acabado va ANTES del HUD y los subtítulos, así el texto queda nítido.
# Los Shorts V05 ya aprobados (27-30 dic) NO usan este estilo y no se rehacen.
import v05s_cine
from v05s_cine import *
import characters_v2, acabado

characters_v2.activar()
acabado.activar()


class ShortV6(ShortV5):
    def scene_at(self, i, t):
        fr = super().scene_at(i, t)
        return acabado.grade(fr, t).convert("RGBA")
