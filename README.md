# RICH DISC v3.0

> Administrador moderno, ligero y personalizable de **Discord Rich Presence** para Windows: vista previa en vivo, buscador rápido de GIFs, subida permanente de archivos locales, presets, detección automática de Discord y soporte completo para las funciones modernas de Rich Presence.

**Creado por:** [SolynDei (Saphyniel)](https://solyndei.github.io/) · **Lampyris Games**  
**Repositorio:** [github.com/SolynDei/rich-disc](https://github.com/SolynDei/rich-disc)

---

## Novedades de la v3.0

- **Rich Presence moderno:**
  - **Tipo de actividad (`ActivityType`):** *Playing*, *Listening*, *Watching* y *Competing*.
  - **Texto en lista de amigos (`StatusDisplayType`):** elige mostrar el nombre de la app, tus Detalles o tu Estado rotatorio.
  - **Enlaces clicables:** agrega URLs al pulsar Detalles, Estado, Imagen Grande e Imagen Pequeña.
  - **Barra de progreso y Grupo (`Party`):** barra estilo reproductor (`start + end`) y contador `(actual / máximo)`.
- **Detección automática de Discord y auto-reconexión:** detecta en tiempo real si `Discord.exe`, `DiscordPTB`, `DiscordCanary` o `Vesktop` están abiertos, con reconexión automática y guardia de instancia única.
- **GIFs en 1 clic sin bloqueos:** tarjetas limpias con botones directos (**`Grande`**, **`Pequeña`**, **`+`**, **`★`**), miniaturas ligeras en Giphy (incluye Tendencias), Nekos.best con categorías rápidas, OtakuGIFs y Pixabay.
- **Subida local permanente:** selector nativo (sin bloqueos), **Drag & Drop** y **pegar con `Ctrl+V`**, compatible con **Catbox Permanente**, **Mi Supabase Storage**, **Discord Webhook CDN**, **ImgBB** e **Imgur**.
- **Presets rápidos y actualización en vivo:** guarda perfiles completos y cambia al instante sin desconectar.

---

## Uso rápido

### Opción A: Ejecutable portátil (`.exe`)
1. Ejecuta `build_exe.bat` (o abre `dist\RichDisc.exe` si ya está compilado).

### Opción B: Desde Python
```bash
git clone https://github.com/SolynDei/rich-disc.git
cd rich-disc
pip install -r requirements.txt
python main.py
```

---

## Créditos y Licencia

Desarrollado por **SolynDei (Saphyniel)** bajo **Lampyris Games**.  
Distribuido bajo licencia **MIT**.
