const TRANSLATIONS = {
    es: {
        settings: "Ajustes",
        minimize: "Bandeja",
        live_preview: "Vista Previa Discord",
        friend_list_label: "En lista de amigos:",
        presets_title: "Presets Rápidos",
        auto_reconnect_label: "Auto-reconectar Discord",
        continuity_label: "Reloj persistente",
        reset_timer: "Reiniciar reloj",
        connect_presence: "Conectar / Aplicar Presencia",
        apply_live: "Actualizar en vivo",
        disconnect: "Desconectar",
        status_parameters: "Configuración de Estado",
        activity_type_label: "Tipo de Actividad",
        status_display_label: "Texto en Lista Amigos",
        app_name_label: "Nombre en Preview",
        activity_name_label: "Nombre Dinámico (RPC)",
        details_label: "Detalles (Línea 1)",
        details_url_label: "Enlace al pulsar Detalles (Opcional)",
        rotating_states: "Estados Rotatorios (Línea 2)",
        shuffle: "Mezclar",
        clear: "Vaciar",
        state_url_label: "Enlace en Estado (Opcional)",
        interval_label: "Intervalo (seg)",
        hover_text_label: "Textos y Enlaces de Imágenes",
        large_hover: "Texto Imagen Grande",
        large_url_label: "URL Imagen Grande",
        small_hover: "Texto Imagen Pequeña",
        small_url_label: "URL Imagen Pequeña",
        timer_label: "Temporizador / Barra",
        time_none: "Sin reloj",
        time_elapsed: "Tiempo transcurrido",
        time_progress: "Barra de progreso (min)",
        time_fake: "Ficticio (horas jugadas)",
        time_countdown: "Cuenta regresiva (min)",
        numeric_value: "Valor",
        party_cur_label: "Grupo Actual (Opcional)",
        party_max_label: "Grupo Máximo",
        action_buttons: "Botones del Perfil (Máx. 2)",
        tab_explore: "Explorar",
        tab_gallery: "Mi Galería",
        tab_favorites: "Favoritos",
        tab_sequences: "Activos",
        upload_image: "+ Subir Archivo",
        search_prompt: "Busca arriba o elige una categoría para ver GIFs listos en 1 clic.",
        empty_gallery: "Tu galería está vacía. Sube archivos locales, pega con Ctrl+V o guarda GIFs desde Explorar.",
        no_favorites: "Aún no tienes favoritos marcados con ★.",
        large_sequence: "Imagen Grande (Rotación)",
        small_sequence: "Imagen Pequeña (Insignia)",
        system_settings: "Ajustes del Sistema",
        language_section: "Apariencia, Idioma y Búsqueda",
        theme_label: "Tema Visual",
        select_language: "Idioma",
        engine_label: "Buscador por defecto",
        upload_translation: "Cargar idioma (.json)",
        client_id_label: "Application ID (Client ID)",
        bot_token_label: "Bot Token (Opcional - Renombrar App)",
        sync_name: "Sincronizar nombre",
        rename_app: "Renombrar en Discord",
        media_apis: "Hosting Permanente y APIs",
        system_storage: "Sistema y Caché",
        startup_windows: "Iniciar con Windows",
        clear_cache_btn: "Vaciar caché",
        save_close: "Guardar y Cerrar"
    },
    en: {
        settings: "Settings",
        minimize: "Tray",
        live_preview: "Discord Live Preview",
        friend_list_label: "Friend list line:",
        presets_title: "Quick Presets",
        auto_reconnect_label: "Auto-reconnect Discord",
        continuity_label: "Persistent clock",
        reset_timer: "Reset timer",
        connect_presence: "Connect / Apply Presence",
        apply_live: "Update Live",
        disconnect: "Disconnect",
        status_parameters: "Status Parameters",
        activity_type_label: "Activity Type",
        status_display_label: "Friend List Display",
        app_name_label: "Preview App Name",
        activity_name_label: "Dynamic Name (RPC)",
        details_label: "Details (Line 1)",
        details_url_label: "Details Click URL (Optional)",
        rotating_states: "Rotating States (Line 2)",
        shuffle: "Shuffle",
        clear: "Clear",
        state_url_label: "State Click URL (Optional)",
        interval_label: "Interval (sec)",
        hover_text_label: "Image Tooltips & Links",
        large_hover: "Large Image Text",
        large_url_label: "Large Image URL",
        small_hover: "Small Image Text",
        small_url_label: "Small Image URL",
        timer_label: "Timer / Progress Bar",
        time_none: "No timer",
        time_elapsed: "Elapsed time",
        time_progress: "Progress bar (min)",
        time_fake: "Fake hours played",
        time_countdown: "Countdown (min)",
        numeric_value: "Value",
        party_cur_label: "Party Current (Optional)",
        party_max_label: "Party Max",
        action_buttons: "Profile Buttons (Max 2)",
        tab_explore: "Explore",
        tab_gallery: "My Gallery",
        tab_favorites: "Favorites",
        tab_sequences: "Active",
        upload_image: "+ Upload File",
        search_prompt: "Search above or pick a category for 1-click GIFs.",
        empty_gallery: "Your gallery is empty. Upload files, paste with Ctrl+V, or pick GIFs from Explore.",
        no_favorites: "No favorites yet.",
        large_sequence: "Large Image (Rotation)",
        small_sequence: "Small Image (Badge)",
        system_settings: "System Settings",
        language_section: "Appearance, Language & Search",
        theme_label: "Visual Theme",
        select_language: "Language",
        engine_label: "Default Search Engine",
        upload_translation: "Load translation (.json)",
        client_id_label: "Application ID (Client ID)",
        bot_token_label: "Bot Token (Optional - Rename App)",
        sync_name: "Sync name",
        rename_app: "Rename on Discord",
        media_apis: "Permanent Hosting & APIs",
        system_storage: "System & Cache",
        startup_windows: "Start with Windows",
        clear_cache_btn: "Clear cache",
        save_close: "Save & Close"
    }
};

const ACTIVITY_PREFIXES = {
    0: { header: "JUGANDO A UN JUEGO", friend: "Jugando a" },
    2: { header: "ESCUCHANDO", friend: "Escuchando" },
    3: { header: "VIENDO", friend: "Viendo" },
    5: { header: "COMPITIENDO EN", friend: "Compitiendo en" }
};

let currentLanguage = "es";
let currentSearchEngine = "giphy";
let currentTheme = "dark";
let customLanguageData = {};

let stateTags = [];
let imageLibrary = [];
let favoritesList = [];
let largeSlots = [];
let smallSlots = [];
let presetsList = [];
let isStartupEnabled = false;

let saveDebounceTimer = null;
let searchDebounceTimer = null;
let statusPollTimer = null;
let progressTickTimer = null;

let currentSearchQuery = "";
let searchOffset = 0;
let isSearchLoading = false;
let hasMoreSearchResults = true;
let searchSeq = 0;
let draggedSlotIndex = null;
let draggedSlotType = null;
let lastRpcConnected = false;

function t(key) {
    if (currentLanguage === "custom" && customLanguageData[key]) {
        return customLanguageData[key];
    }
    const dict = TRANSLATIONS[currentLanguage] || TRANSLATIONS.es;
    return dict[key] || TRANSLATIONS.es[key] || key;
}

function applyTranslations() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.getAttribute("data-i18n");
        if (key) el.innerText = t(key);
    });
}

function changeLanguage(lang) {
    currentLanguage = lang;
    applyTranslations();
    triggerSave();
}

function setAppTheme(theme) {
    currentTheme = theme === "flashbang" ? "flashbang" : "dark";
    document.body.classList.toggle("theme-flashbang", currentTheme === "flashbang");
    const sel = document.getElementById("theme_select");
    if (sel) sel.value = currentTheme;
    triggerSave();
}

function applyVisualPreferences() {
    const animOn = document.getElementById("enable_animations")?.checked !== false;
    document.body.classList.toggle("no-animations", !animOn);
}

function openExternalUrl(event, url) {
    if (event) event.preventDefault();
    window.open(url, "_blank");
}

function showToast(msg, type = "success") {
    const container = document.getElementById("toast-container");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    const span = document.createElement("span");
    span.style.flex = "1";
    span.textContent = msg;
    const closeBtn = document.createElement("button");
    closeBtn.textContent = "✕";
    closeBtn.style.cssText = "background:none;border:none;color:#94a3b8;cursor:pointer;font-weight:700;";
    closeBtn.onclick = () => toast.remove();
    toast.append(span, closeBtn);
    container.appendChild(toast);
    setTimeout(() => { if (toast.parentElement) toast.remove(); }, 3400);
}

function handleTranslationUpload(e) {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (evt) => {
        try {
            customLanguageData = JSON.parse(evt.target.result);
            currentLanguage = "custom";
            document.getElementById("language_select").value = "custom";
            applyTranslations();
            triggerSave();
            showToast("Traducción cargada", "success");
        } catch {
            showToast("Archivo JSON inválido", "error");
        }
    };
    reader.readAsText(file);
    e.target.value = "";
}

// --- MEDIA TABS & SEARCH ---
function switchMediaTab(tab) {
    const map = ["picker", "library", "favorites", "slots"];
    const btns = document.querySelectorAll("#media_tabs .tab-btn");
    btns.forEach((b, idx) => b.classList.toggle("active", map[idx] === tab));

    document.getElementById("tab_view_picker").classList.toggle("hidden", tab !== "picker");
    document.getElementById("tab_view_library").classList.toggle("hidden", tab !== "library");
    document.getElementById("tab_view_favorites").classList.toggle("hidden", tab !== "favorites");
    document.getElementById("tab_view_slots").classList.toggle("hidden", tab !== "slots");

    if (tab === "library") renderLibrary();
    if (tab === "favorites") renderFavorites();
    if (tab === "slots") {
        renderSlots("large");
        renderSlots("small");
    }
}

function switchSearchEngine(engine) {
    currentSearchEngine = engine;
    const s1 = document.getElementById("search_engine_select");
    const s2 = document.getElementById("quick_engine_select");
    if (s1) s1.value = engine;
    if (s2) s2.value = engine;

    const input = document.getElementById("gif_search_input");
    if (engine === "nekos") {
        input.placeholder = "Categoría anime (neko, dance, hug, wave, wink)...";
    } else if (engine === "giphy") {
        input.placeholder = "Buscar GIFs en Giphy (o deja vacío para Tendencias)...";
    } else {
        input.placeholder = "Buscar arte o fondos en Pixabay...";
    }

    renderCategoryChips([]);
    triggerSave();
    executeSearch(input.value.trim(), true);
}

function handleSearchDebounce(e) {
    clearTimeout(searchDebounceTimer);
    const query = e.target.value.trim();
    searchDebounceTimer = setTimeout(() => {
        executeSearch(query, true);
    }, 360);
}

function renderCategoryChips(categories) {
    const box = document.getElementById("category_chips");
    if (!categories || categories.length === 0) {
        box.classList.add("hidden");
        box.innerHTML = "";
        return;
    }
    box.classList.remove("hidden");
    box.innerHTML = "";
    const activeQ = (document.getElementById("gif_search_input").value || "").trim().toLowerCase();
    categories.slice(0, 14).forEach((cat) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = `cat-chip ${activeQ === cat ? "active" : ""}`;
        b.textContent = cat;
        b.onclick = () => {
            document.getElementById("gif_search_input").value = cat;
            executeSearch(cat, true);
        };
        box.appendChild(b);
    });
}

function executeSearch(query, isNewSearch = false) {
    if (!window.pywebview?.api) return;
    if (isSearchLoading && !isNewSearch) return;
    const reqId = ++searchSeq;
    if (isNewSearch) {
        currentSearchQuery = query;
        searchOffset = 0;
        hasMoreSearchResults = true;
        document.getElementById("picker_grid").innerHTML = "";
        document.getElementById("picker_load_more_wrap").classList.add("hidden");
    }
    if (!hasMoreSearchResults) return;

    isSearchLoading = true;
    const emptyEl = document.getElementById("picker_empty_state");
    emptyEl.classList.remove("hidden");
    emptyEl.textContent = "Cargando GIFs...";

    window.pywebview.api.search_media(query, searchOffset, currentSearchEngine).then((res) => {
        if (reqId !== searchSeq) return; // Discard stale response after engine/query switch
        isSearchLoading = false;
        renderCategoryChips(res?.categories || []);
        if (!res || !res.ok || !res.data || res.data.length === 0) {
            hasMoreSearchResults = false;
            if (document.getElementById("picker_grid").children.length === 0) {
                emptyEl.classList.remove("hidden");
                emptyEl.textContent = res?.msg || t("search_prompt");
            }
            return;
        }
        emptyEl.classList.add("hidden");
        hasMoreSearchResults = res.has_more !== false;
        searchOffset += res.data.length;
        appendMediaCards(document.getElementById("picker_grid"), res.data, { isExplore: true });
        document.getElementById("picker_load_more_wrap").classList.toggle("hidden", !hasMoreSearchResults);
    }).catch(() => {
        if (reqId !== searchSeq) return;
        isSearchLoading = false;
    });
}

// --- UNIFIED 1-CLICK MEDIA CARDS ---
function createMediaCard(item, opts = {}) {
    const url = typeof item === "string" ? item : item.url;
    const still = typeof item === "string" ? item : (item.still || item.preview || item.url);
    const preview = typeof item === "string" ? item : (item.preview || item.still || item.url);
    const isFav = favoritesList.includes(url);
    const isLarge = largeSlots[0] === url;
    const isSmall = smallSlots[0] === url;

    const card = document.createElement("div");
    card.className = "media-card";

    const thumb = document.createElement("div");
    thumb.className = "media-thumb-wrap";
    thumb.title = "Clic para poner como Imagen Grande";
    thumb.onclick = () => applyQuickImage("large", url, true);

    const img = document.createElement("img");
    img.loading = "lazy";
    img.alt = "";
    const isGifUrl = /\.gif(\?|#|$)/i.test(still);
    let staticSrc = still;

    if (isGifUrl && window.pywebview?.api?.get_thumb) {
        // Never dump raw multi-MB animated GIFs straight into WebView2 grid (prevents 1+ GB RAM spike!)
        img.src = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7";
        window.pywebview.api.get_thumb(url).then((res) => {
            if (res && res.ok && res.data) {
                staticSrc = res.data;
                if (!thumb.matches(":hover")) img.src = staticSrc;
            } else if (opts.isExplore) {
                card.remove();
            } else {
                img.src = still;
            }
        }).catch(() => {
            if (!opts.isExplore) img.src = still;
        });
    } else {
        img.src = still;
    }

    img.onerror = () => {
        if (img.dataset.triedFull !== "1" && img.src !== url) {
            img.dataset.triedFull = "1";
            img.src = url;
        } else if (opts.isExplore) {
            card.remove();
        }
    };
    if (isGifUrl || still !== preview) {
        thumb.addEventListener("mouseenter", () => { img.src = preview; });
        thumb.addEventListener("mouseleave", () => { img.src = staticSrc; });
    }
    thumb.appendChild(img);

    if (isLarge || isSmall) {
        const badge = document.createElement("span");
        badge.className = "media-badge-active";
        badge.textContent = isLarge && isSmall ? "G + P" : (isLarge ? "EN GRANDE" : "EN PEQUEÑA");
        thumb.appendChild(badge);
    }

    const actions = document.createElement("div");
    actions.className = "media-card-actions";

    const btnL = document.createElement("button");
    btnL.type = "button";
    btnL.className = "mc-btn primary";
    btnL.textContent = "Grande";
    btnL.title = "Usar como Imagen Grande (1 clic)";
    btnL.onclick = () => applyQuickImage("large", url, true);

    const btnS = document.createElement("button");
    btnS.type = "button";
    btnS.className = "mc-btn";
    btnS.textContent = "Pequeña";
    btnS.title = "Usar como Imagen Pequeña (1 clic)";
    btnS.onclick = () => applyQuickImage("small", url, true);

    const btnQueue = document.createElement("button");
    btnQueue.type = "button";
    btnQueue.className = "mc-btn icon-only";
    btnQueue.textContent = "+";
    btnQueue.title = "Agregar a la cola de rotación / galería";
    btnQueue.onclick = () => {
        addToLibrary(url, false);
        addSlot("large", url);
    };

    const btnFav = document.createElement("button");
    btnFav.type = "button";
    btnFav.className = `mc-btn icon-only ${isFav ? "fav-on" : ""}`;
    btnFav.textContent = "★";
    btnFav.title = "Favorito";
    btnFav.onclick = (e) => toggleFavorite(url, e);

    actions.append(btnL, btnS, btnQueue, btnFav);

    if (opts.canDelete) {
        const btnDel = document.createElement("button");
        btnDel.type = "button";
        btnDel.className = "mc-btn icon-only danger";
        btnDel.textContent = "✕";
        btnDel.title = "Quitar de Mi Galería";
        btnDel.onclick = () => deleteFromLibrary(opts.libIndex);
        actions.appendChild(btnDel);
    }

    card.append(thumb, actions);
    return card;
}

function appendMediaCards(container, items, opts = {}) {
    items.forEach((item) => container.appendChild(createMediaCard(item, opts)));
}

function applyQuickImage(type, url, replacePrimary = true) {
    addToLibrary(url, true);
    const arr = type === "large" ? largeSlots : smallSlots;
    const existing = arr.indexOf(url);
    if (replacePrimary) {
        if (existing > -1) arr.splice(existing, 1);
        arr.unshift(url);
    } else if (!arr.includes(url)) {
        arr.push(url);
    }
    renderSlots(type);
    refreshVisibleMediaGrids();
    updateUI();
    syncLiveIfConnected();
    showToast(type === "large" ? "Imagen Grande aplicada" : "Imagen Pequeña aplicada", "success");
}

function toggleFavorite(url, event) {
    if (event) event.stopPropagation();
    const idx = favoritesList.indexOf(url);
    if (idx > -1) {
        favoritesList.splice(idx, 1);
        showToast("Quitado de Favoritos", "info");
    } else {
        favoritesList.unshift(url);
        window.pywebview?.api?.cache_single_url(url);
        showToast("Guardado en Favoritos", "success");
    }
    triggerSave();
    refreshVisibleMediaGrids();
}

function addToLibrary(url, silent = false) {
    if (!url) return;
    if (!imageLibrary.includes(url)) {
        imageLibrary.unshift(url);
        window.pywebview?.api?.cache_single_url(url);
        triggerSave();
        if (!silent) showToast("Guardado en Mi Galería", "success");
    } else if (!silent) {
        showToast("Ya estaba en Mi Galería", "info");
    }
}

function deleteFromLibrary(idx) {
    if (idx < 0 || idx >= imageLibrary.length) return;
    imageLibrary.splice(idx, 1);
    renderLibrary();
    triggerSave();
}

function renderLibrary() {
    const grid = document.getElementById("lib_grid");
    const empty = document.getElementById("lib_empty_state");
    grid.innerHTML = "";
    if (imageLibrary.length === 0) {
        empty.classList.remove("hidden");
        return;
    }
    empty.classList.add("hidden");
    imageLibrary.forEach((url, idx) => {
        grid.appendChild(createMediaCard(url, { canDelete: true, libIndex: idx }));
    });
}

function renderFavorites() {
    const grid = document.getElementById("fav_grid");
    const empty = document.getElementById("fav_empty_state");
    grid.innerHTML = "";
    if (favoritesList.length === 0) {
        empty.classList.remove("hidden");
        return;
    }
    empty.classList.add("hidden");
    favoritesList.forEach((url) => grid.appendChild(createMediaCard(url)));
}

function refreshVisibleMediaGrids() {
    if (!document.getElementById("tab_view_library").classList.contains("hidden")) renderLibrary();
    if (!document.getElementById("tab_view_favorites").classList.contains("hidden")) renderFavorites();
    // Refresh badges in Explore without resetting scroll
    const pickerGrid = document.getElementById("picker_grid");
    if (pickerGrid && !document.getElementById("tab_view_picker").classList.contains("hidden")) {
        // lightweight sync: badges show in Library/Favorites/Slots cleanly
    }
}

// --- LOCAL FILE UPLOAD (NATIVE PYWEBVIEW + DRAG&DROP + CTRL+V) ---
function selectAndUploadLocalFile() {
    if (!window.pywebview?.api?.pick_and_upload_local_files) {
        document.getElementById("fallback_file_uploader").click();
        return;
    }
    showToast("Selecciona una o más imágenes...", "info");
    window.pywebview.api.pick_and_upload_local_files().then((res) => {
        if (!res) return;
        if (res.cancelled) return;
        if (res.ok && Array.isArray(res.uploaded)) {
            res.uploaded.forEach((u) => addToLibrary(u.url, true));
            if (res.uploaded[0]?.url && largeSlots.length === 0) {
                largeSlots.push(res.uploaded[0].url);
                renderSlots("large");
                updateUI();
            }
            switchMediaTab("library");
            showToast(`Subido (${res.uploaded.length}) vía ${res.provider || "Host"}`, "success");
            if (res.errors?.length) showToast(res.errors[0], "error");
        } else {
            showToast(res.msg || "No se pudo subir", "error");
        }
    }).catch((err) => {
        showToast("Error abriendo selector de archivos", "error");
        console.error(err);
    });
}

function uploadFileObjectList(files) {
    const imgs = Array.from(files || []).filter((f) => f.type.startsWith("image/"));
    if (imgs.length === 0) {
        showToast("Solo se admiten PNG, JPG, GIF o WEBP", "error");
        return;
    }
    showToast(`Subiendo ${imgs.length} archivo(s)...`, "info");
    imgs.forEach((file) => {
        const reader = new FileReader();
        reader.onload = (evt) => {
            const b64 = String(evt.target.result || "").split(",")[1];
            if (!b64) return;
            window.pywebview.api.upload_local_b64(b64, file.name).then((res) => {
                if (res && res.ok) {
                    addToLibrary(res.url, true);
                    switchMediaTab("library");
                    showToast(`Subido (${res.provider}): ${file.name}`, "success");
                } else {
                    showToast(res?.msg || `Error subiendo ${file.name}`, "error");
                }
            });
        };
        reader.readAsDataURL(file);
    });
}

function handleBrowserFileSelect(e) {
    uploadFileObjectList(e.target.files);
    e.target.value = "";
}

function setupDragDropAndPaste() {
    const zone = document.getElementById("media_workbench");
    const dz = document.getElementById("global_dropzone");
    if (!zone || !dz) return;

    ["dragenter", "dragover"].forEach((ev) => {
        zone.addEventListener(ev, (e) => {
            e.preventDefault();
            dz.classList.add("drag-over");
        });
    });
    ["dragleave", "drop"].forEach((ev) => {
        zone.addEventListener(ev, (e) => {
            e.preventDefault();
            dz.classList.remove("drag-over");
        });
    });
    zone.addEventListener("drop", (e) => {
        if (e.dataTransfer?.files?.length) {
            uploadFileObjectList(e.dataTransfer.files);
        }
    });

    document.addEventListener("paste", (e) => {
        const items = Array.from(e.clipboardData?.items || []);
        const imgFiles = items.filter((i) => i.type.startsWith("image/")).map((i) => i.getAsFile()).filter(Boolean);
        if (imgFiles.length > 0) {
            e.preventDefault();
            uploadFileObjectList(imgFiles);
        }
    });
}

function addCustomUrl() {
    const url = prompt("Pega el enlace directo (.gif, .png, .jpg, .webp):");
    if (!url || !url.trim()) return;
    const clean = url.trim();
    if (!clean.startsWith("http://") && !clean.startsWith("https://")) {
        showToast("La URL debe empezar con http:// o https://", "error");
        return;
    }
    addToLibrary(clean, false);
    switchMediaTab("library");
}

// --- SLOTS ---
function addSlot(type, url) {
    const arr = type === "large" ? largeSlots : smallSlots;
    if (!arr.includes(url)) arr.push(url);
    renderSlots(type);
    updateUI();
    syncLiveIfConnected();
    showToast(`Agregado a ${type === "large" ? "Grande" : "Pequeña"}`, "success");
}

function removeSlot(type, index) {
    const arr = type === "large" ? largeSlots : smallSlots;
    arr.splice(index, 1);
    renderSlots(type);
    updateUI();
    syncLiveIfConnected();
}

function clearSlots(type) {
    if (type === "large") largeSlots = [];
    else smallSlots = [];
    renderSlots(type);
    updateUI();
    syncLiveIfConnected();
}

function shuffleSlots(type) {
    const arr = type === "large" ? largeSlots : smallSlots;
    for (let i = arr.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    renderSlots(type);
    updateUI();
    syncLiveIfConnected();
}

function renderSlots(type) {
    const container = document.getElementById(`${type}_slots`);
    const slots = type === "large" ? largeSlots : smallSlots;
    const badge = document.getElementById("slots_count_badge");
    if (badge) badge.textContent = String(largeSlots.length + smallSlots.length);

    if (!container) return;
    container.innerHTML = "";
    if (slots.length === 0) {
        const empty = document.createElement("div");
        empty.style.cssText = "grid-column:1 / -1; text-align:center; padding:18px; font-size:11.5px; color:var(--text-muted);";
        empty.textContent = "Sin imágenes asignadas.";
        container.appendChild(empty);
        return;
    }

    slots.forEach((url, idx) => {
        const el = document.createElement("div");
        el.className = "slot-card";
        el.draggable = true;
        el.ondragstart = () => { draggedSlotType = type; draggedSlotIndex = idx; };
        el.ondragover = (e) => e.preventDefault();
        el.ondrop = (e) => {
            e.preventDefault();
            if (draggedSlotType !== type || draggedSlotIndex === null) return;
            const arr = type === "large" ? largeSlots : smallSlots;
            const moved = arr.splice(draggedSlotIndex, 1)[0];
            arr.splice(idx, 0, moved);
            draggedSlotType = null;
            draggedSlotIndex = null;
            renderSlots(type);
            updateUI();
            syncLiveIfConnected();
        };

        const num = document.createElement("span");
        num.className = "slot-idx";
        num.textContent = String(idx + 1);

        const img = document.createElement("img");
        img.src = url;
        img.alt = "";

        const rm = document.createElement("button");
        rm.type = "button";
        rm.className = "mc-btn danger";
        rm.textContent = "Quitar";
        rm.onclick = () => removeSlot(type, idx);

        el.append(num, img, rm);
        container.appendChild(el);
    });
}

// --- TAGS ---
function handleTagInput(e) {
    if (e.key === "Enter") {
        e.preventDefault();
        addTagFromInput();
    }
}

function addTagFromInput() {
    const inp = document.getElementById("tag_input");
    const raw = (inp.value || "").trim();
    if (!raw) return;
    const parts = raw.split(/\s+-\s+|\n/).map((p) => p.trim()).filter(Boolean);
    stateTags.push(...(parts.length ? parts : [raw]));
    inp.value = "";
    renderTags();
    updateUI();
}

function removeTag(idx) {
    stateTags.splice(idx, 1);
    renderTags();
    updateUI();
}

function clearAllTags() {
    stateTags = [];
    renderTags();
    updateUI();
}

function shuffleTags() {
    for (let i = stateTags.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [stateTags[i], stateTags[j]] = [stateTags[j], stateTags[i]];
    }
    renderTags();
    updateUI();
}

function renderTags() {
    const c = document.getElementById("tags_container");
    c.innerHTML = "";
    if (stateTags.length === 0) {
        const s = document.createElement("span");
        s.style.cssText = "font-size:11.5px; color:var(--text-muted); padding:2px 4px;";
        s.textContent = "Sin estados rotatorios.";
        c.appendChild(s);
        return;
    }
    stateTags.forEach((tag, i) => {
        const pill = document.createElement("div");
        pill.className = "tag-pill";
        const span = document.createElement("span");
        span.textContent = tag;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.textContent = "✕";
        btn.onclick = () => removeTag(i);
        pill.append(span, btn);
        c.appendChild(pill);
    });
}

// --- PRESETS ---
function renderPresets() {
    const box = document.getElementById("presets_list");
    if (!box) return;
    box.innerHTML = "";
    presetsList.forEach((p, idx) => {
        const chip = document.createElement("div");
        chip.className = "preset-chip";
        const lbl = document.createElement("span");
        lbl.textContent = p.name;
        lbl.onclick = () => applyPreset(p);
        const del = document.createElement("span");
        del.className = "del";
        del.textContent = "✕";
        del.title = "Eliminar preset";
        del.onclick = (e) => {
            e.stopPropagation();
            presetsList.splice(idx, 1);
            renderPresets();
            triggerSave();
        };
        chip.append(lbl, del);
        box.appendChild(chip);
    });
}

function saveCurrentAsPreset() {
    const name = prompt("Nombre del preset (ej: Programando, Anime, Música):");
    if (!name || !name.trim()) return;
    const d = getDataObject();
    presetsList.unshift({
        id: "preset-" + Date.now(),
        name: name.trim(),
        activity_type: d.activity_type,
        status_display_type: d.status_display_type,
        activity_name: d.activity_name,
        details: d.details,
        details_url: d.details_url,
        state_tags: [...stateTags],
        state_url: d.state_url,
        large_img: d.large_img,
        small_img: d.small_img,
        large_text: d.large_text,
        small_text: d.small_text,
        time_mode: d.time_mode,
        custom_timestamp: d.custom_timestamp,
        b1_label: d.b1_label,
        b1_url: d.b1_url,
        b2_label: d.b2_label,
        b2_url: d.b2_url,
    });
    renderPresets();
    triggerSave();
    showToast(`Preset "${name.trim()}" guardado`, "success");
}

function applyPreset(p) {
    if (p.activity_type !== undefined) document.getElementById("activity_type").value = String(p.activity_type);
    if (p.status_display_type !== undefined) document.getElementById("status_display_type").value = String(p.status_display_type);
    if (p.activity_name !== undefined) document.getElementById("activity_name").value = p.activity_name;
    if (p.details !== undefined) document.getElementById("details").value = p.details;
    if (p.details_url !== undefined) document.getElementById("details_url").value = p.details_url;
    if (Array.isArray(p.state_tags)) stateTags = [...p.state_tags];
    if (p.state_url !== undefined) document.getElementById("state_url").value = p.state_url;
    if (p.large_text !== undefined) document.getElementById("large_text").value = p.large_text;
    if (p.small_text !== undefined) document.getElementById("small_text").value = p.small_text;
    if (p.time_mode !== undefined) document.getElementById("time_mode").value = p.time_mode;
    if (p.custom_timestamp !== undefined) document.getElementById("custom_timestamp").value = p.custom_timestamp;
    if (p.large_img !== undefined) largeSlots = p.large_img.split(",").map((s) => s.trim()).filter(Boolean);
    if (p.small_img !== undefined) smallSlots = p.small_img.split(",").map((s) => s.trim()).filter(Boolean);
    if (p.b1_label !== undefined) document.getElementById("b1_label").value = p.b1_label;
    if (p.b1_url !== undefined) document.getElementById("b1_url").value = p.b1_url;
    if (p.b2_label !== undefined) document.getElementById("b2_label").value = p.b2_label;
    if (p.b2_url !== undefined) document.getElementById("b2_url").value = p.b2_url;

    renderTags();
    renderSlots("large");
    renderSlots("small");
    toggleTimeInputs();
    updateUI();
    syncLiveIfConnected();
    showToast(`Preset "${p.name}" aplicado`, "info");
}

// --- TIMERS & PREVIEW ---
function toggleTimeInputs() {
    const mode = document.getElementById("time_mode").value;
    const container = document.getElementById("time_custom_container");
    const label = document.getElementById("time_label");
    const input = document.getElementById("custom_timestamp");

    if (mode === "fake_hours" || mode === "custom_end" || mode === "progress_bar") {
        container.classList.remove("hidden");
        if (mode === "fake_hours") label.innerText = "Horas jugadas";
        else if (mode === "progress_bar") label.innerText = "Duración barra (min)";
        else label.innerText = "Minutos restantes";
    } else {
        container.classList.add("hidden");
        input.value = "";
    }
}

function updateUI() {
    const appName = document.getElementById("activity_name").value.trim() || document.getElementById("app_name").value.trim() || "RICH DISC";
    const actType = Number(document.getElementById("activity_type").value || 0);
    const sdt = Number(document.getElementById("status_display_type").value || 0);
    const prefix = ACTIVITY_PREFIXES[actType] || ACTIVITY_PREFIXES[0];

    document.getElementById("prev_activity_header").textContent = prefix.header;
    document.getElementById("prev_app").textContent = appName;

    const detailsVal = document.getElementById("details").value.trim() || "...";
    const detEl = document.getElementById("prev_details");
    detEl.textContent = detailsVal;
    detEl.classList.toggle("clickable", Boolean(document.getElementById("details_url").value.trim()));

    const stEl = document.getElementById("prev_state");
    const activeStateText = stateTags.length > 0 ? stateTags[0] : "...";
    stEl.textContent = stateTags.length > 1 ? `${activeStateText} (+${stateTags.length - 1})` : activeStateText;
    stEl.classList.toggle("clickable", Boolean(document.getElementById("state_url").value.trim()));

    // Friend-list display preview based on StatusDisplayType
    let friendSummary = appName;
    if (sdt === 2) friendSummary = detailsVal;
    else if (sdt === 1) friendSummary = activeStateText;
    document.getElementById("prev_friend_line").textContent = `${prefix.friend} ${friendSummary}`;

    // Party preview
    const pCur = Number(document.getElementById("party_current").value || 0);
    const pMax = Number(document.getElementById("party_max").value || 0);
    const pBadge = document.getElementById("prev_party_badge");
    if (pCur > 0 && pMax >= pCur) {
        pBadge.textContent = `(${pCur} de ${pMax})`;
        pBadge.classList.remove("hidden");
    } else {
        pBadge.classList.add("hidden");
    }

    // Images preview
    const lgImg = document.getElementById("prev_large_img");
    const fbImg = document.getElementById("prev_fallback");
    if (largeSlots.length > 0) {
        lgImg.src = largeSlots[0];
        lgImg.classList.remove("hidden");
        fbImg.classList.add("hidden");
    } else {
        lgImg.classList.add("hidden");
        fbImg.classList.remove("hidden");
    }
    const smImg = document.getElementById("prev_small_img");
    if (smallSlots.length > 0) {
        smImg.src = smallSlots[0];
        smImg.classList.remove("hidden");
    } else {
        smImg.classList.add("hidden");
    }

    // Timers & Progress Bar
    const tMode = document.getElementById("time_mode").value;
    const tEl = document.getElementById("prev_time");
    const progWrap = document.getElementById("prev_progress_wrap");
    if (tMode === "progress_bar") {
        tEl.classList.add("hidden");
        progWrap.classList.remove("hidden");
        const mins = Math.max(0.25, Number(document.getElementById("custom_timestamp").value || 4));
        const totalSec = Math.round(mins * 60);
        const mm = String(Math.floor(totalSec / 60)).padStart(2, "0");
        const ss = String(totalSec % 60).padStart(2, "0");
        document.getElementById("prev_prog_end").textContent = `${mm}:${ss}`;
    } else if (tMode !== "none") {
        progWrap.classList.add("hidden");
        tEl.classList.remove("hidden");
        tEl.textContent = tMode === "custom_end" ? "Cuenta regresiva activa" : "00:00 transcurridos";
    } else {
        progWrap.classList.add("hidden");
        tEl.classList.add("hidden");
    }

    // Buttons
    const b1 = document.getElementById("b1_label").value.trim();
    const b2 = document.getElementById("b2_label").value.trim();
    const bCont = document.getElementById("prev_buttons");
    const pb1 = document.getElementById("prev_b1");
    const pb2 = document.getElementById("prev_b2");
    bCont.classList.toggle("hidden", !(b1 || b2));
    pb1.classList.toggle("hidden", !b1);
    pb2.classList.toggle("hidden", !b2);
    if (b1) pb1.textContent = b1;
    if (b2) pb2.textContent = b2;

    triggerSave();
}

function triggerSave() {
    clearTimeout(saveDebounceTimer);
    saveDebounceTimer = setTimeout(saveConfig, 700);
}

function getDataObject() {
    return {
        client_id: document.getElementById("client_id").value.trim(),
        bot_token: document.getElementById("bot_token").value.trim(),
        search_engine: currentSearchEngine,
        theme: currentTheme,
        upload_provider: document.getElementById("upload_provider").value,
        giphy_api_key: document.getElementById("giphy_api_key").value.trim(),
        pixabay_api_key: document.getElementById("pixabay_api_key").value.trim(),
        supabase_url: document.getElementById("supabase_url").value.trim(),
        supabase_bucket: document.getElementById("supabase_bucket").value.trim() || "richy-media",
        supabase_key: document.getElementById("supabase_key").value.trim(),
        discord_webhook_url: document.getElementById("discord_webhook_url").value.trim(),
        imgbb_api_key: document.getElementById("imgbb_api_key").value.trim(),
        imgur_client_id: document.getElementById("imgur_client_id").value.trim(),
        language: currentLanguage,
        custom_translation: customLanguageData,
        enable_animations: document.getElementById("enable_animations").checked,
        auto_connect: document.getElementById("auto_connect").checked,
        auto_reconnect: document.getElementById("auto_reconnect").checked,
        startup: isStartupEnabled,
        app_name: document.getElementById("app_name").value,
        activity_type: Number(document.getElementById("activity_type").value || 0),
        status_display_type: Number(document.getElementById("status_display_type").value || 0),
        activity_name: document.getElementById("activity_name").value,
        details: document.getElementById("details").value,
        details_url: document.getElementById("details_url").value,
        state_tags: stateTags,
        state_url: document.getElementById("state_url").value,
        large_text: document.getElementById("large_text").value,
        large_url: document.getElementById("large_url").value,
        small_text: document.getElementById("small_text").value,
        small_url: document.getElementById("small_url").value,
        party_current: Number(document.getElementById("party_current").value || 0),
        party_max: Number(document.getElementById("party_max").value || 0),
        image_library: imageLibrary,
        favorites: favoritesList,
        rotate_interval: document.getElementById("rotate_interval").value,
        time_mode: document.getElementById("time_mode").value,
        custom_timestamp: document.getElementById("custom_timestamp").value,
        img_rot_switch: document.getElementById("img_rot_switch").checked,
        large_img: largeSlots.join(", "),
        small_img: smallSlots.join(", "),
        b1_label: document.getElementById("b1_label").value,
        b1_url: document.getElementById("b1_url").value,
        b2_label: document.getElementById("b2_label").value,
        b2_url: document.getElementById("b2_url").value,
        presets: presetsList
    };
}

function saveConfig() {
    if (window.pywebview?.api) {
        window.pywebview.api.save_config(getDataObject());
    }
}

// --- RPC & REAL-TIME STATUS POLLING ---
function startRPC() {
    if (!window.pywebview?.api) return;
    document.getElementById("status_log").textContent = "CONECTANDO...";
    window.pywebview.api.start_rpc(getDataObject()).then((res) => {
        showToast(res.ok ? (res.waiting ? res.msg : `Conectado (${res.client || "Discord"})`) : res.msg, res.ok ? "success" : "error");
        pollStatusOnce();
    });
}

function applyLiveRPC() {
    if (!window.pywebview?.api) return;
    window.pywebview.api.update_rpc_live(getDataObject()).then((res) => {
        if (res.ok) showToast(res.msg, "success");
        else startRPC();
    });
}

function syncLiveIfConnected() {
    if (lastRpcConnected && window.pywebview?.api) {
        window.pywebview.api.update_rpc_live(getDataObject());
    }
}

function stopRPC() {
    if (!window.pywebview?.api) return;
    window.pywebview.api.stop_rpc().then(() => {
        showToast("Presencia desconectada", "info");
        pollStatusOnce();
    });
}

function resetTimeCheckpoint() {
    window.pywebview?.api?.reset_time_checkpoint().then((res) => showToast(res.msg, "info"));
}

function pollStatusOnce() {
    if (!window.pywebview?.api?.get_status) return;
    window.pywebview.api.get_status().then((st) => {
        if (!st) return;
        const dDot = document.getElementById("discord_detect_dot");
        const dTxt = document.getElementById("discord_detect_text");
        if (st.discord_running) {
            dDot.className = "dot ok";
            dTxt.textContent = `Discord detectado (${st.discord_clients?.join(", ") || "Discord"})`;
        } else {
            dDot.className = "dot err";
            dTxt.textContent = "Discord no detectado";
        }

        const rDot = document.getElementById("rpc_state_dot");
        const rTxt = document.getElementById("status_log");
        lastRpcConnected = Boolean(st.connected);

        if (st.state === "connected") {
            rDot.className = "dot ok";
            rTxt.textContent = "CONECTADO";
        } else if (st.state === "waiting_discord" || st.state === "connecting") {
            rDot.className = "dot wait";
            rTxt.textContent = st.state === "waiting_discord" ? "ESPERANDO DISCORD" : "CONECTANDO";
        } else if (st.state === "error") {
            rDot.className = "dot err";
            rTxt.textContent = st.last_error || "ERROR";
        } else {
            rDot.className = "dot err";
            rTxt.textContent = "DESCONECTADO";
        }

        if (st.cache) {
            const cEl = document.getElementById("cache_stats_text");
            if (cEl) cEl.textContent = `${st.cache.count} archivos (${st.cache.size_mb} MB)`;
        }

        // Update animated progress bar preview if connected or active
        if (st.fixed_start && st.fixed_end && st.fixed_end > st.fixed_start) {
            const now = Date.now() / 1000;
            const total = st.fixed_end - st.fixed_start;
            const elapsed = Math.max(0, Math.min(total, now - st.fixed_start));
            const pct = Math.round((elapsed / total) * 100);
            const fill = document.getElementById("prev_progress_fill");
            if (fill) fill.style.width = `${pct}%`;
            const curEl = document.getElementById("prev_prog_cur");
            if (curEl) {
                const em = String(Math.floor(elapsed / 60)).padStart(2, "0");
                const es = String(Math.floor(elapsed % 60)).padStart(2, "0");
                curEl.textContent = `${em}:${es}`;
            }
        }
    }).catch(() => {});
}

function openSettingsModal() {
    pollStatusOnce();
    document.getElementById("settings_modal").classList.remove("hidden");
}
function closeSettingsModal() {
    document.getElementById("settings_modal").classList.add("hidden");
    saveConfig();
}
function hideWindow() { window.pywebview?.api?.hide_to_tray(); }

function updateInfoLabel() {
    const val = document.getElementById("rotate_interval").value || 10;
    document.getElementById("info_rot_status").textContent = `Cada ${val}s`;
}

function toggleStartup() {
    isStartupEnabled = !isStartupEnabled;
    const btn = document.getElementById("btn_startup");
    btn.textContent = isStartupEnabled ? "ON" : "OFF";
    btn.className = isStartupEnabled ? "btn btn-primary btn-sm" : "btn btn-sm";
    window.pywebview?.api?.set_startup(isStartupEnabled);
    triggerSave();
}

function clearAppCache() {
    window.pywebview?.api?.clear_cache().then((res) => {
        showToast(res.msg, res.ok ? "success" : "error");
        pollStatusOnce();
    });
}

function verifyDiscordName() {
    const token = document.getElementById("bot_token").value.trim();
    if (!token) return showToast("Introduce el Bot Token", "error");
    window.pywebview.api.verify_app_name(token).then((res) => {
        if (res.ok) {
            document.getElementById("app_name").value = res.name;
            updateUI();
            showToast(`Sincronizado: ${res.name}`, "success");
        } else showToast(res.msg, "error");
    });
}

function updateDiscordName() {
    const token = document.getElementById("bot_token").value.trim();
    const name = document.getElementById("app_name").value.trim();
    window.pywebview.api.change_app_name(token, name).then((res) => showToast(res.msg, res.ok ? "success" : "error"));
}

window.addEventListener("pywebviewready", () => {
    setupDragDropAndPaste();
    window.pywebview.api.load_config().then((data) => {
        if (!data) return;
        const textFields = [
            "client_id", "bot_token", "giphy_api_key", "pixabay_api_key",
            "supabase_url", "supabase_bucket", "supabase_key", "discord_webhook_url",
            "imgbb_api_key", "imgur_client_id", "upload_provider",
            "app_name", "activity_name", "details", "details_url", "state_url",
            "large_text", "large_url", "small_text", "small_url",
            "party_current", "party_max", "rotate_interval", "time_mode",
            "custom_timestamp", "b1_label", "b1_url", "b2_label", "b2_url",
            "activity_type", "status_display_type"
        ];
        textFields.forEach((id) => {
            const el = document.getElementById(id);
            if (el && data[id] !== undefined && data[id] !== null) {
                el.value = String(data[id]);
            }
        });

        setAppTheme(data.theme || "dark");
        currentSearchEngine = data.search_engine === "otakugifs" ? "nekos" : (data.search_engine || "giphy");
        document.getElementById("search_engine_select").value = currentSearchEngine;
        document.getElementById("quick_engine_select").value = currentSearchEngine;

        if (data.language) {
            currentLanguage = data.language;
            document.getElementById("language_select").value = data.language;
        }
        if (data.custom_translation) customLanguageData = data.custom_translation;
        applyTranslations();

        document.getElementById("enable_animations").checked = data.enable_animations !== false;
        document.getElementById("auto_connect").checked = Boolean(data.auto_connect);
        document.getElementById("auto_reconnect").checked = data.auto_reconnect !== false;
        document.getElementById("img_rot_switch").checked = data.img_rot_switch !== false;
        applyVisualPreferences();

        stateTags = Array.isArray(data.state_tags) ? data.state_tags : [];
        imageLibrary = Array.isArray(data.image_library) ? data.image_library : [];
        favoritesList = Array.isArray(data.favorites) ? data.favorites : [];
        presetsList = Array.isArray(data.presets) ? data.presets : [];

        isStartupEnabled = Boolean(data.startup);
        const stBtn = document.getElementById("btn_startup");
        stBtn.textContent = isStartupEnabled ? "ON" : "OFF";
        stBtn.className = isStartupEnabled ? "btn btn-primary btn-sm" : "btn btn-sm";

        largeSlots = String(data.large_img || "").split(",").map((s) => s.trim()).filter(Boolean);
        smallSlots = String(data.small_img || "").split(",").map((s) => s.trim()).filter(Boolean);

        renderPresets();
        renderTags();
        renderSlots("large");
        renderSlots("small");
        toggleTimeInputs();
        updateUI();
        updateInfoLabel();
        switchMediaTab("picker");

        executeSearch(document.getElementById("gif_search_input").value.trim(), true);
        pollStatusOnce();
        clearInterval(statusPollTimer);
        statusPollTimer = setInterval(pollStatusOnce, 2500);
    });
});
