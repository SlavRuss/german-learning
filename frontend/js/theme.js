function initTheme() {
    const savedTheme = localStorage.getItem('darkMode');
    const savedVision = localStorage.getItem('visionMode');
    
    let isDark = false;
    let isVision = false;
    
    if (savedTheme !== null) {
        isDark = savedTheme === 'true';
    } else {
        isDark = false;
    }
    
    if (savedVision !== null) {
        isVision = savedVision === 'true';
    } else {
        isVision = false;
    }
    
    if (isDark) {
        document.body.classList.add('dark-mode');
    } else {
        document.body.classList.remove('dark-mode');
    }
    
    if (isVision) {
        document.body.classList.add('vision-mode');
        document.body.style.zoom = '125%';
    } else {
        document.body.classList.remove('vision-mode');
        document.body.style.zoom = '100%';
    }
    
    updateThemeToggleButton();
    updateVisionToggleButton();
    
    return isDark;
}

function toggleTheme() {
    const isDark = document.body.classList.toggle('dark-mode');
    localStorage.setItem('darkMode', isDark);
    updateThemeToggleButton();
    return isDark;
}

function toggleVision() {
    const isVision = document.body.classList.toggle('vision-mode');
    localStorage.setItem('visionMode', isVision);
    
    if (isVision) {
        document.body.style.zoom = '125%';
    } else {
        document.body.style.zoom = '100%';
    }
    
    updateVisionToggleButton();
    return isVision;
}

function updateThemeToggleButton() {
    const isDark = document.body.classList.contains('dark-mode');
    const themeBtn = document.getElementById('themeToggleBtn');
    
    if (themeBtn) {
        themeBtn.textContent = isDark ? '☀️ Светлая тема' : '🌙 Тёмная тема';
    }
    
    const settingsDarkMode = document.getElementById('settingsDarkMode');
    if (settingsDarkMode) {
        settingsDarkMode.checked = isDark;
    }
}

function updateVisionToggleButton() {
    const isVision = document.body.classList.contains('vision-mode');
    const visionBtn = document.getElementById('visionToggleBtn');
    
    if (visionBtn) {
        visionBtn.textContent = isVision ? '👁️ Обычный режим' : '👁️‍🗨️ Версия для слабовидящих';
    }
}

function applyThemeToElement(element, darkClass) {
    if (document.body.classList.contains('dark-mode')) {
        element.classList.add(darkClass);
    } else {
        element.classList.remove(darkClass);
    }
}

function watchSystemTheme(callback) {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    const handler = (e) => {
        const savedTheme = localStorage.getItem('darkMode');
        if (savedTheme === null) {
            if (e.matches) {
                document.body.classList.add('dark-mode');
            } else {
                document.body.classList.remove('dark-mode');
            }
            updateThemeToggleButton();
            if (callback) callback(e.matches);
        }
    };
    mediaQuery.addEventListener('change', handler);
    return () => mediaQuery.removeEventListener('change', handler);
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initTheme);
} else {
    initTheme();
}