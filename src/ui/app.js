const TRANSLATIONS = {
    en: {
        settings: "Settings",
        minimize: "Minimize",
        live_preview: "Live Preview",
        playing_game: "Playing a game",
        status_label: "Status:",
        disconnected: "DISCONNECTED",
        connected: "CONNECTED",
        rotation_label: "Rotation:",
        continuity_label: "Continuity:",
        reset_timer: "Reset Timer",
        connect_presence: "Connect Presence",
        disconnect: "Disconnect",
        status_parameters: "Status Parameters",
        app_name_label: "App Name",
        details_label: "Details (Line 1)",
        rotating_states: "Rotating States",
        shuffle: "Shuffle",
        clear: "Clear",
        interval_label: "Interval:",
        hover_text_label: "Image Hover Tooltips",
        large_hover: "Large Image Text",
        small_hover: "Small Image Text",
        timer_label: "Timer / Continuity",
        time_none: "No timer",
        time_elapsed: "Elapsed Time (Persistent)",
        time_fake: "Fake: Hours Played",
        time_countdown: "Countdown (Minutes Left)",
        numeric_value: "Numeric value",
        action_buttons: "Action Buttons (URLs)",
        tab_explore: "Explore",
        tab_favorites: "Favorites",
        tab_gallery: "Gallery",
        tab_sequences: "Slots",
        rotate_label: "Rotate:",
        search_prompt: "Type in the search bar to find media.",
        no_favorites: "No items in Favorites yet.",
        gallery_title: "Collection & Uploads",
        upload_image: "+ Upload Local File",
        empty_gallery: "Your gallery is empty. Click any GIF to add or upload local files.",
        large_sequence: "Large Sequence (+L)",
        small_sequence: "Small Sequence (+S)",
        system_settings: "System Settings",
        language_section: "Theme & Language",
        theme_label: "Visual Theme",
        engine_label: "Search Provider",
        select_language: "Interface Language",
        upload_translation: "Upload Custom Translation (.json)",
        client_id_label: "Application ID (Client ID)",
        bot_token_label: "Bot Token (Optional - Rename)",
        sync_name: "Sync",
        rename_app: "Rename",
        media_apis: "Media APIs & Hosting",
        imgur_label: "Imgur Client ID (Optional)",
        performance_visuals: "Performance & Visual Effects",
        spotlight_effect: "Spotlight Effect:",
        animations_blur: "Animations & Backdrop Blur:",
        system_storage: "System & Storage",
        startup_windows: "Start with Windows:",
        local_cache: "Local Cache:",
        clear_cache_btn: "Clear",
        save_close: "Save & Close",
        fav_btn: "Fav",
        add_large: "+ Large",
        add_small: "+ Small",
        remove: "Remove"
    },
    es: {
        settings: "Ajustes",
        minimize: "Minimizar",
        live_preview: "Vista Previa",
        playing_game: "Jugando a un juego",
        status_label: "Estado:",
        disconnected: "DESCONECTADO",
        connected: "CONECTADO",
        rotation_label: "Rotación:",
        continuity_label: "Continuidad:",
        reset_timer: "Reiniciar Reloj",
        connect_presence: "Conectar Estado",
        disconnect: "Desconectar",
        status_parameters: "Parámetros de Estado",
        app_name_label: "Nombre Aplicación",
        details_label: "Detalles (Línea 1)",
        rotating_states: "Estados Rotatorios",
        shuffle: "Mezclar",
        clear: "Limpiar",
        interval_label: "Intervalo de cambio:",
        hover_text_label: "Hover Text de Imágenes (Tooltip)",
        large_hover: "Texto sobre Imagen Grande",
        small_hover: "Texto sobre Imagen Pequeña",
        timer_label: "Temporizador / Continuidad",
        time_none: "Sin tiempo",
        time_elapsed: "Tiempo Transcurrido (Guarda continuidad)",
        time_fake: "Ficticio: Horas Jugadas",
        time_countdown: "Cuenta Regresiva (Minutos Restantes)",
        numeric_value: "Valor numérico",
        action_buttons: "Botones Interactivos (Enlaces)",
        tab_explore: "Explorar",
        tab_favorites: "Favoritos",
        tab_gallery: "Galería",
        tab_sequences: "Secuencias",
        rotate_label: "Rotar:",
        search_prompt: "Escribe en el buscador para encontrar contenido.",
        no_favorites: "No tienes ningún archivo guardado en Favoritos.",
        gallery_title: "Colección & Subidas",
        upload_image: "+ Subir Imagen Local",
        empty_gallery: "Tu galería está vacía. Haz clic en cualquier GIF para agregarlo o sube archivos.",
        large_sequence: "Secuencia: Grande (+G)",
        small_sequence: "Secuencia: Pequeña (+P)",
        system_settings: "Ajustes del Sistema",
        language_section: "Tema e Idioma",
        theme_label: "Tema Visual",
        engine_label: "Proveedor de Búsqueda",
        select_language: "Idioma de la Interfaz",
        upload_translation: "Cargar Traducción Personalizada (.json)",
        client_id_label: "Application ID (Client ID)",
        bot_token_label: "Bot Token (Opcional - Renombrar)",
        sync_name: "Sincronizar",
        rename_app: "Renombrar",
        media_apis: "APIs Multimedia y Hostings",
        imgur_label: "Imgur Client ID (Opcional)",
        performance_visuals: "Rendimiento y Efectos Visuales",
        spotlight_effect: "Efecto Spotlight (Resplandor):",
        animations_blur: "Animaciones y Desenfoque:",
        system_storage: "Sistema y Almacenamiento",
        startup_windows: "Iniciar con Windows:",
        local_cache: "Caché Local:",
        clear_cache_btn: "Vaciar",
        save_close: "Guardar y Cerrar",
        fav_btn: "Fav",
        add_large: "+ Grande",
        add_small: "+ Pequeña",
        remove: "Quitar"
    }
};

let currentLanguage = 'en';
let currentSearchEngine = 'nekos';
let currentTheme = 'dark';
let customLanguageData = {};

let stateTags = [];
let imageLibrary = [];
let favoritesList = [];
let isStartupEnabled = false;
let saveDebounceTimer = null;
let searchDebounceTimer = null;

let largeSlots = [];
let smallSlots = [];

let draggedSlotIndex = null;
let draggedSlotType = null;

// Infinite Scroll State
let currentSearchQuery = '';
let searchOffset = 0;
let isSearchLoading = false;
let hasMoreSearchResults = true;

function t(key) {
    if (currentLanguage === 'custom' && customLanguageData[key]) {
        return customLanguageData[key];
    }
    const dict = TRANSLATIONS[currentLanguage] || TRANSLATIONS.en;
    return dict[key] || TRANSLATIONS.en[key] || key;
}

function applyTranslations() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        el.innerText = t(key);
    });
}

function changeLanguage(lang) {
    currentLanguage = lang;
    applyTranslations();
    triggerSave();
}

function setAppTheme(theme) {
    currentTheme = theme;
    const body = document.body;
    const select = document.getElementById('theme_select');

    if (theme === 'flashbang') {
        body.classList.add('theme-flashbang');
        if (select) select.value = 'flashbang';
    } else {
        body.classList.remove('theme-flashbang');
        if (select) select.value = 'dark';
    }
    triggerSave();
}

function switchSearchEngine(engine) {
    currentSearchEngine = engine;
    document.getElementById('search_engine_select').value = engine;
    document.getElementById('quick_engine_select').value = engine;
    
    const input = document.getElementById('gif_search_input');
    if (engine === 'nekos') {
        input.placeholder = 'Search (e.g., neko, dance, hug)...';
    } else if (engine === 'giphy') {
        input.placeholder = 'Search GIFs on Giphy...';
    } else {
        input.placeholder = 'Search media on Pixabay...';
    }
    
    triggerSave();
    const query = input.value.trim();
    executeSearch(query, true);
}

function openExternalUrl(event, url) {
    if (event) event.preventDefault();
    window.open(url, '_blank');
}

function handleTranslationUpload(e) {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (evt) => {
        try {
            const data = JSON.parse(evt.target.result);
            customLanguageData = data;
            currentLanguage = 'custom';
            document.getElementById('language_select').value = 'custom';
            applyTranslations();
            triggerSave();
            showToast("Custom translation loaded!", "success");
        } catch {
            showToast("Invalid JSON file", "error");
        }
    };
    reader.readAsText(file);
    e.target.value = '';
}

// Spotlight Tracker
document.addEventListener('mousemove', (e) => {
    if (document.body.classList.contains('no-spotlight')) return;
    document.querySelectorAll('.spotlight-card').forEach(card => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty('--mouse-x', `${x}px`);
        card.style.setProperty('--mouse-y', `${y}px`);
    });
});

function applyVisualPreferences() {
    const spotlightEnabled = document.getElementById('enable_spotlight').checked;
    const animEnabled = document.getElementById('enable_animations').checked;

    if (!spotlightEnabled) document.body.classList.add('no-spotlight');
    else document.body.classList.remove('no-spotlight');

    if (!animEnabled) document.body.classList.add('no-animations');
    else document.body.classList.remove('no-animations');
}

function showToast(msg, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `<span class="flex-1 truncate">${msg}</span><button onclick="this.parentElement.remove()" class="text-gray-400 hover:text-white font-bold cursor-pointer">✕</button>`;
    container.appendChild(toast);
    setTimeout(() => { if (toast.parentElement) toast.remove(); }, 3000);
}

function switchMediaTab(tab) {
    const glider = document.getElementById('tab_glider');
    const tabs = document.querySelectorAll('#media_tabs .tab-btn');
    
    tabs.forEach(t => t.classList.remove('active'));
    
    document.getElementById('tab_view_picker').classList.add('hidden');
    document.getElementById('tab_view_favorites').classList.add('hidden');
    document.getElementById('tab_view_library').classList.add('hidden');
    document.getElementById('tab_view_slots').classList.add('hidden');

    let activeIndex = 0;
    if (tab === 'picker') {
        activeIndex = 0;
        document.getElementById('tab_view_picker').classList.remove('hidden');
    } else if (tab === 'favorites') {
        activeIndex = 1;
        document.getElementById('tab_view_favorites').classList.remove('hidden');
        renderFavorites();
    } else if (tab === 'library') {
        activeIndex = 2;
        document.getElementById('tab_view_library').classList.remove('hidden');
        renderLibrary();
    } else if (tab === 'slots') {
        activeIndex = 3;
        document.getElementById('tab_view_slots').classList.remove('hidden');
    }

    tabs[activeIndex].classList.add('active');
    let offsetLeft = 0;
    for (let i = 0; i < activeIndex; i++) {
        offsetLeft += tabs[i].offsetWidth + 2;
    }
    glider.style.transform = `translateX(${offsetLeft}px)`;
    glider.style.width = `${tabs[activeIndex].offsetWidth}px`;
}

// Búsqueda con Scroll Infinito Balanceado
function handleSearchDebounce(e) {
    clearTimeout(searchDebounceTimer);
    const query = e.target.value.trim();
    if (!query && currentSearchEngine !== 'nekos') {
        currentSearchQuery = '';
        document.getElementById('masonry_col_0').innerHTML = '';
        document.getElementById('masonry_col_1').innerHTML = '';
        document.getElementById('picker_empty_state').classList.remove('hidden');
        document.getElementById('picker_loading_spinner').classList.add('hidden');
        return;
    }
    searchDebounceTimer = setTimeout(() => {
        executeSearch(query, true);
    }, 400);
}

function executeSearch(query, isNewSearch = false) {
    if (isSearchLoading) return;
    if (isNewSearch) {
        currentSearchQuery = query;
        searchOffset = 0;
        hasMoreSearchResults = true;
        document.getElementById('masonry_col_0').innerHTML = '';
        document.getElementById('masonry_col_1').innerHTML = '';
    }

    if (!hasMoreSearchResults) return;

    isSearchLoading = true;
    document.getElementById('picker_empty_state').classList.add('hidden');
    document.getElementById('picker_loading_spinner').classList.remove('hidden');

    window.pywebview.api.search_media(query, searchOffset).then(res => {
        isSearchLoading = false;
        document.getElementById('picker_loading_spinner').classList.add('hidden');

        if (!res.ok || !res.data || res.data.length === 0) {
            hasMoreSearchResults = false;
            if (isNewSearch && document.getElementById('masonry_col_0').children.length === 0) {
                document.getElementById('picker_empty_state').classList.remove('hidden');
                document.getElementById('picker_empty_state').innerText = res.msg || t('search_prompt');
            }
            return;
        }

        hasMoreSearchResults = res.has_more !== false;
        searchOffset += res.data.length;
        renderPickerGIFs(res.data);
    });
}

// Distribución Equitativa entre Columnas
function renderPickerGIFs(items) {
    const col0 = document.getElementById('masonry_col_0');
    const col1 = document.getElementById('masonry_col_1');

    items.forEach((item) => {
        const isFav = favoritesList.includes(item.url);
        const card = document.createElement('div');
        card.className = 'gif-card group';
        card.onclick = () => {
            addToLibrary(item.url);
        };

        card.innerHTML = `
            <img src="${item.still || item.url}" loading="lazy" class="w-full">
            <div class="gif-overlay">
                <div class="flex justify-end">
                    <button onclick="toggleFavorite('${item.url}', event)" class="btn-fav-large ${isFav ? 'active' : ''}">
                        <svg class="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg>
                        <span class="text-[11px] font-bold">${t('fav_btn')}</span>
                    </button>
                </div>
                <div class="text-[10px] text-white/90 bg-black/60 px-2 py-0.5 rounded text-center backdrop-blur-sm">
                    Click: Add to Gallery
                </div>
            </div>
        `;

        card.addEventListener('mouseenter', () => { card.querySelector('img').src = item.url; });
        card.addEventListener('mouseleave', () => { card.querySelector('img').src = item.still || item.url; });

        // Inserción equitativa evaluando la altura real o cantidad de hijos de cada columna
        if (col0.offsetHeight <= col1.offsetHeight) {
            col0.appendChild(card);
        } else {
            col1.appendChild(card);
        }
    });
}

function initInfiniteScrollObserver() {
    const sentinel = document.getElementById('picker_sentinel');
    const container = document.getElementById('picker_scroll_container');

    const observer = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && !isSearchLoading && hasMoreSearchResults) {
            executeSearch(currentSearchQuery, false);
        }
    }, {
        root: container,
        rootMargin: '250px'
    });

    observer.observe(sentinel);
}

// Favoritos
function renderFavorites() {
    const col0 = document.getElementById('fav_col_0');
    const col1 = document.getElementById('fav_col_1');
    const emptyState = document.getElementById('fav_empty_state');
    
    col0.innerHTML = '';
    col1.innerHTML = '';

    if (favoritesList.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }
    emptyState.classList.add('hidden');

    favoritesList.forEach((url) => {
        const card = document.createElement('div');
        card.className = 'gif-card';
        card.innerHTML = `
            <img src="${url}" loading="lazy" class="w-full">
            <div class="gif-overlay">
                <div class="flex justify-end">
                    <button onclick="toggleFavorite('${url}', event)" class="btn-fav-large active">
                        <svg class="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg>
                        <span class="text-[11px] font-bold">${t('fav_btn')}</span>
                    </button>
                </div>
                <div class="flex gap-1">
                    <button onclick="addSlot('large', '${url}')" class="flex-1 py-1 rounded bg-[var(--accent)] hover:bg-[var(--accent-hover)] text-[10px] font-bold text-white transition">${t('add_large')}</button>
                    <button onclick="addSlot('small', '${url}')" class="flex-1 py-1 rounded bg-white/20 hover:bg-white/30 text-[10px] font-bold text-white transition">${t('add_small')}</button>
                </div>
            </div>
        `;
        if (col0.offsetHeight <= col1.offsetHeight) {
            col0.appendChild(card);
        } else {
            col1.appendChild(card);
        }
    });
}

function toggleFavorite(url, event) {
    if (event) event.stopPropagation();
    const idx = favoritesList.indexOf(url);
    if (idx > -1) {
        favoritesList.splice(idx, 1);
        showToast("Removed from Favorites", 'info');
    } else {
        favoritesList.push(url);
        window.pywebview.api.cache_single_url(url);
        showToast("Added to Favorites", 'success');
    }
    triggerSave();
    
    if (!document.getElementById('tab_view_favorites').classList.contains('hidden')) {
        renderFavorites();
    }
    if (!document.getElementById('tab_view_library').classList.contains('hidden')) {
        renderLibrary();
    }
}

// Galería
function addToLibrary(url) {
    if (!imageLibrary.includes(url)) {
        imageLibrary.push(url);
        window.pywebview.api.cache_single_url(url);
        triggerSave();
        showToast("Added to Gallery", 'success');
    } else {
        showToast("Already in Gallery", 'info');
    }
}

function renderLibrary() {
    const col0 = document.getElementById('lib_col_0');
    const col1 = document.getElementById('lib_col_1');
    const emptyState = document.getElementById('lib_empty_state');
    
    col0.innerHTML = '';
    col1.innerHTML = '';

    if (imageLibrary.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }
    emptyState.classList.add('hidden');

    imageLibrary.forEach((url, index) => {
        const isFav = favoritesList.includes(url);
        const card = document.createElement('div');
        card.className = 'gif-card';
        card.innerHTML = `
            <img src="${url}" loading="lazy" class="w-full">
            <div class="gif-overlay">
                <div class="flex justify-between items-center">
                    <button onclick="deleteFromLibrary(${index})" class="p-1 rounded bg-red-600/80 hover:bg-red-600 text-white text-[10px] font-bold transition">
                        ✕ ${t('remove')}
                    </button>
                    <button onclick="toggleFavorite('${url}', event)" class="btn-fav-large ${isFav ? 'active' : ''}">
                        <svg class="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg>
                        <span class="text-[11px] font-bold">${t('fav_btn')}</span>
                    </button>
                </div>
                <div class="flex gap-1">
                    <button onclick="addSlot('large', '${url}')" class="flex-1 py-1 rounded bg-[var(--accent)] hover:bg-[var(--accent-hover)] text-[10px] font-bold text-white transition">${t('add_large')}</button>
                    <button onclick="addSlot('small', '${url}')" class="flex-1 py-1 rounded bg-white/20 hover:bg-white/30 text-[10px] font-bold text-white transition">${t('add_small')}</button>
                </div>
            </div>
        `;
        if (col0.offsetHeight <= col1.offsetHeight) {
            col0.appendChild(card);
        } else {
            col1.appendChild(card);
        }
    });
}

function deleteFromLibrary(idx) {
    imageLibrary.splice(idx, 1);
    renderLibrary();
    triggerSave();
}

function handleFileSelect(e) {
    const files = Array.from(e.target.files).filter(f => f.type.startsWith('image/'));
    if (files.length === 0) return;

    showToast(`Uploading ${files.length} file(s)...`, 'info');
    files.forEach(file => {
        const reader = new FileReader();
        reader.onload = (evt) => {
            const b64 = evt.target.result.split(',')[1];
            window.pywebview.api.upload_to_imgur(b64).then(res => {
                if (res.ok) {
                    addToLibrary(res.url);
                    renderLibrary();
                } else {
                    showToast(res.msg, 'error');
                }
            });
        };
        reader.readAsDataURL(file);
    });
    e.target.value = '';
}

// Slots & Secuencias
function addSlot(type, url) {
    if (type === 'large') largeSlots.push(url);
    else smallSlots.push(url);
    renderSlots(type);
    updateUI();
    showToast(`Added to ${type === 'large' ? 'Large' : 'Small'} sequence`);
}

function removeSlot(type, index) {
    if (type === 'large') largeSlots.splice(index, 1);
    else smallSlots.splice(index, 1);
    renderSlots(type);
    updateUI();
}

function clearSlots(type) {
    if (type === 'large') largeSlots = [];
    else smallSlots = [];
    renderSlots(type);
    updateUI();
}

function shuffleSlots(type) {
    const arr = type === 'large' ? largeSlots : smallSlots;
    if (arr.length === 0) return;
    for (let i = arr.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    renderSlots(type);
    updateUI();
}

function renderSlots(type) {
    const container = document.getElementById(type + '_slots');
    const slots = type === 'large' ? largeSlots : smallSlots;

    if (slots.length === 0) {
        container.innerHTML = `<span class="col-span-3 text-[10px] text-gray-500 italic text-center py-4">Empty sequence.</span>`;
        return;
    }

    let html = '';
    slots.forEach((url, idx) => {
        html += `
        <div class="slot-item bento-subcard p-1 flex flex-col gap-1 relative group" draggable="true" ondragstart="handleSlotDragStart('${type}', ${idx}, event)" ondragover="handleSlotDragOver(event)" ondrop="handleSlotDrop('${type}', ${idx}, event)">
            <span class="absolute top-1 left-1 bg-[var(--accent)] text-white text-[8px] font-bold rounded px-1 z-10">${idx + 1}</span>
            <img src="${url}" class="w-full h-14 object-cover rounded">
            <button onclick="removeSlot('${type}', ${idx})" class="text-[9px] text-red-400 hover:text-red-300 font-medium py-0.5">${t('remove')}</button>
        </div>`;
    });
    container.innerHTML = html;
}

function handleSlotDragStart(type, index, e) {
    draggedSlotType = type;
    draggedSlotIndex = index;
    e.target.classList.add('dragging');
}

function handleSlotDragOver(e) { e.preventDefault(); }

function handleSlotDrop(type, targetIndex, e) {
    e.preventDefault();
    if (draggedSlotType !== type || draggedSlotIndex === null) return;
    const arr = type === 'large' ? largeSlots : smallSlots;
    const item = arr.splice(draggedSlotIndex, 1)[0];
    arr.splice(targetIndex, 0, item);
    draggedSlotIndex = null;
    draggedSlotType = null;
    renderSlots(type);
    updateUI();
}

function handleTagInput(e) {
    if (e.key === 'Enter' && e.target.value.trim() !== '') {
        const parts = e.target.value.split('-').map(p => p.trim()).filter(Boolean);
        stateTags.push(...parts);
        e.target.value = '';
        renderTags();
        updateUI();
    }
}

function removeTag(idx) { stateTags.splice(idx, 1); renderTags(); updateUI(); }
function clearAllTags() { stateTags = []; renderTags(); updateUI(); }
function shuffleTags() {
    for (let i = stateTags.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [stateTags[i], stateTags[j]] = [stateTags[j], stateTags[i]];
    }
    renderTags();
    updateUI();
}

function renderTags() {
    const c = document.getElementById('tags_container');
    if (stateTags.length === 0) {
        c.innerHTML = '<span class="text-[10px] text-gray-500 italic py-1">No rotating states.</span>';
        return;
    }
    c.innerHTML = '';
    stateTags.forEach((t, i) => {
        c.innerHTML += `<div class="tag-pill"><span>${t}</span><button onclick="removeTag(${i})">✕</button></div>`;
    });
}

function toggleTimeInputs() {
    const mode = document.getElementById('time_mode').value;
    const container = document.getElementById('time_custom_container');
    const label = document.getElementById('time_label');
    const input = document.getElementById('custom_timestamp');

    if (mode === 'fake_hours' || mode === 'custom_end') {
        container.classList.remove('hidden');
        label.innerText = mode === 'fake_hours' ? t('time_fake') : t('time_countdown');
    } else {
        container.classList.add('hidden');
        input.value = '';
    }
}

function resetTimeCheckpoint() {
    window.pywebview.api.reset_time_checkpoint().then(res => {
        showToast(res.msg, "info");
    });
}

function updateUI() {
    document.getElementById('prev_app').innerText = document.getElementById('app_name').value || 'Sanctuary';
    document.getElementById('prev_details').innerText = document.getElementById('details').value || '...';

    if (stateTags.length > 0) {
        document.getElementById('prev_state').innerText = `Rotating (${stateTags.length}) states...`;
        document.getElementById('prev_state').style.color = "var(--accent)";
    } else {
        document.getElementById('prev_state').innerText = "...";
        document.getElementById('prev_state').style.color = "#B5BAC1";
    }

    if (largeSlots.length > 0) {
        document.getElementById('prev_large_img').src = largeSlots[0];
        document.getElementById('prev_large_img').classList.remove('hidden');
        document.getElementById('prev_fallback').classList.add('hidden');
    } else {
        document.getElementById('prev_large_img').classList.add('hidden');
        document.getElementById('prev_fallback').classList.remove('hidden');
    }

    if (smallSlots.length > 0) {
        document.getElementById('prev_small_img').src = smallSlots[0];
        document.getElementById('prev_small_img').classList.remove('hidden');
    } else {
        document.getElementById('prev_small_img').classList.add('hidden');
    }

    const tMode = document.getElementById('time_mode').value;
    const tEl = document.getElementById('prev_time');
    if (tMode !== 'none') {
        tEl.classList.remove('hidden');
        tEl.innerText = tMode === 'custom_end' ? "00:00 remaining" : "00:00 elapsed";
    } else {
        tEl.classList.add('hidden');
    }

    const b1 = document.getElementById('b1_label').value;
    const b2 = document.getElementById('b2_label').value;
    const bCont = document.getElementById('prev_buttons');
    const pb1 = document.getElementById('prev_b1');
    const pb2 = document.getElementById('prev_b2');

    if (b1 || b2) bCont.classList.remove('hidden'); else bCont.classList.add('hidden');
    if (b1) { pb1.innerText = b1; pb1.classList.remove('hidden'); } else pb1.classList.add('hidden');
    if (b2) { pb2.innerText = b2; pb2.classList.remove('hidden'); } else pb2.classList.add('hidden');

    triggerSave();
}

function triggerSave() {
    clearTimeout(saveDebounceTimer);
    saveDebounceTimer = setTimeout(saveConfig, 1000);
}

function getDataObject() {
    return {
        client_id: document.getElementById('client_id').value,
        bot_token: document.getElementById('bot_token').value,
        search_engine: currentSearchEngine,
        theme: currentTheme,
        giphy_api_key: document.getElementById('giphy_api_key').value,
        pixabay_api_key: document.getElementById('pixabay_api_key').value,
        imgur_client_id: document.getElementById('imgur_client_id').value,
        language: currentLanguage,
        custom_translation: customLanguageData,
        enable_spotlight: document.getElementById('enable_spotlight').checked,
        enable_animations: document.getElementById('enable_animations').checked,
        app_name: document.getElementById('app_name').value,
        details: document.getElementById('details').value,
        state_tags: stateTags,
        large_text: document.getElementById('large_text').value,
        small_text: document.getElementById('small_text').value,
        image_library: imageLibrary,
        favorites: favoritesList,
        rotate_interval: document.getElementById('rotate_interval').value,
        time_mode: document.getElementById('time_mode').value,
        custom_timestamp: document.getElementById('custom_timestamp').value,
        img_rot_switch: document.getElementById('img_rot_switch').checked,
        large_img: largeSlots.join(', '),
        small_img: smallSlots.join(', '),
        b1_label: document.getElementById('b1_label').value,
        b1_url: document.getElementById('b1_url').value,
        b2_label: document.getElementById('b2_label').value,
        b2_url: document.getElementById('b2_url').value,
        startup: isStartupEnabled
    };
}

function saveConfig() {
    if (window.pywebview) window.pywebview.api.save_config(getDataObject());
}

function startRPC() {
    document.getElementById('status_log').innerText = "CONNECTING...";
    document.getElementById('status_log').className = "font-mono text-amber-400 font-semibold";
    window.pywebview.api.start_rpc(getDataObject()).then(res => {
        document.getElementById('status_log').innerText = res.ok ? t('connected') : res.msg;
        document.getElementById('status_log').className = res.ok ? "font-mono text-emerald-400 font-semibold" : "font-mono text-red-400 font-semibold";
        showToast(res.ok ? "Rich Presence connected" : res.msg, res.ok ? "success" : "error");
    });
}

function stopRPC() {
    window.pywebview.api.stop_rpc().then(res => {
        document.getElementById('status_log').innerText = t('disconnected');
        document.getElementById('status_log').className = "font-mono text-red-400 font-semibold";
        showToast("Disconnected", "info");
    });
}

function openSettingsModal() { document.getElementById('settings_modal').classList.remove('hidden'); }
function closeSettingsModal() { document.getElementById('settings_modal').classList.add('hidden'); saveConfig(); }
function hideWindow() { window.pywebview.api.hide_to_tray(); }
function updateInfoLabel() {
    const val = document.getElementById('rotate_interval').value || 10;
    document.getElementById('info_rot_status').innerText = `Every ${val}s`;
}

function toggleStartup() {
    isStartupEnabled = !isStartupEnabled;
    const btn = document.getElementById('btn_startup');
    btn.innerText = isStartupEnabled ? 'ON' : 'OFF';
    btn.className = isStartupEnabled ? 'text-[11px] px-2.5 py-0.5 rounded bg-[var(--accent)] text-white font-medium' : 'text-[11px] px-2.5 py-0.5 rounded bg-white/10 border border-white/10';
    window.pywebview.api.set_startup(isStartupEnabled);
}

function clearAppCache() {
    window.pywebview.api.clear_cache().then(res => showToast(res.msg, res.ok ? 'success' : 'error'));
}

function verifyDiscordName() {
    const token = document.getElementById('bot_token').value.trim();
    if (!token) return showToast("Enter Bot Token", "error");
    window.pywebview.api.verify_app_name(token).then(res => {
        if (res.ok) {
            document.getElementById('app_name').value = res.name;
            updateUI();
            showToast(`Synced: ${res.name}`);
        } else showToast(res.msg, 'error');
    });
}

function updateDiscordName() {
    const token = document.getElementById('bot_token').value;
    const name = document.getElementById('app_name').value;
    window.pywebview.api.change_app_name(token, name).then(res => showToast(res.msg, res.ok ? 'success' : 'error'));
}

window.addEventListener('pywebviewready', () => {
    window.pywebview.api.load_config().then(data => {
        if (data) {
            const map = ['client_id', 'bot_token', 'giphy_api_key', 'pixabay_api_key', 'imgur_client_id', 'app_name', 'details', 'large_text', 'small_text', 'rotate_interval', 'time_mode', 'custom_timestamp', 'b1_label', 'b1_url', 'b2_label', 'b2_url'];
            map.forEach(id => { if (data[id] !== undefined) document.getElementById(id).value = data[id]; });

            if (data.theme) {
                setAppTheme(data.theme);
            }

            if (data.search_engine) {
                currentSearchEngine = data.search_engine;
                document.getElementById('search_engine_select').value = data.search_engine;
                document.getElementById('quick_engine_select').value = data.search_engine;
            }

            if (data.language) {
                currentLanguage = data.language;
                document.getElementById('language_select').value = data.language;
            }
            if (data.custom_translation) {
                customLanguageData = data.custom_translation;
            }
            applyTranslations();

            if (data.enable_spotlight !== undefined) document.getElementById('enable_spotlight').checked = data.enable_spotlight;
            if (data.enable_animations !== undefined) document.getElementById('enable_animations').checked = data.enable_animations;
            applyVisualPreferences();

            if (data.state_tags) stateTags = data.state_tags;
            if (data.image_library) imageLibrary = data.image_library;
            if (data.favorites) favoritesList = data.favorites;
            if (data.img_rot_switch !== undefined) document.getElementById('img_rot_switch').checked = data.img_rot_switch;

            isStartupEnabled = data.startup || false;
            const btn = document.getElementById('btn_startup');
            btn.innerText = isStartupEnabled ? 'ON' : 'OFF';
            btn.className = isStartupEnabled ? 'text-[11px] px-2.5 py-0.5 rounded bg-[var(--accent)] text-white font-medium' : 'text-[11px] px-2.5 py-0.5 rounded bg-white/10 border border-white/10';

            largeSlots = (data.large_img || '').split(',').map(s => s.trim()).filter(Boolean);
            smallSlots = (data.small_img || '').split(',').map(s => s.trim()).filter(Boolean);

            renderSlots('large');
            renderSlots('small');
            renderTags();
            toggleTimeInputs();
            updateUI();
            updateInfoLabel();
            switchMediaTab('picker');
            initInfiniteScrollObserver();

            // Carga inicial automática de Nekos.best al arrancar
            if (currentSearchEngine === 'nekos') {
                executeSearch('neko', true);
            }
        }
    });
});
