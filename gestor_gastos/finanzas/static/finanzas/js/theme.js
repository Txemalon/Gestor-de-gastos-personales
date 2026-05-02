class ThemeManager {
    constructor() {
        this.init();
    }

    init() {
        this.loadSavedTheme();

        const themeToggle = document.getElementById('themeToggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggleTheme());
        }
    }

    loadSavedTheme() {
        const savedTheme = localStorage.getItem('theme');

        if (savedTheme === 'dark') {
            this.enableDarkMode();
        } else {
            this.enableLightMode();
        }
    }

    toggleTheme() {
        const body = document.body;

        if (body.classList.contains('dark-mode')) {
            this.enableLightMode();
        } else {
            this.enableDarkMode();
        }
    }

    enableDarkMode() {
        document.body.classList.add('dark-mode');
        localStorage.setItem('theme', 'dark');
        this.updateThemeIcons(true);
    }

    enableLightMode() {
        document.body.classList.remove('dark-mode');
        localStorage.setItem('theme', 'light');
        this.updateThemeIcons(false);
    }

    updateThemeIcons(isDark) {
        const lightIcon = document.querySelector('.theme-icon-light');
        const darkIcon = document.querySelector('.theme-icon-dark');

        if (lightIcon && darkIcon) {
            lightIcon.style.display = isDark ? 'none' : 'block';
            darkIcon.style.display = isDark ? 'block' : 'none';
        } else {
            const themeToggle = document.getElementById('themeToggle');
            if (themeToggle) {
                themeToggle.textContent = isDark ? '☀️' : '🌙';
            }
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new ThemeManager();
});