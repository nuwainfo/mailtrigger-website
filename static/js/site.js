class SiteMenu {
    constructor(button, menu) {
        this.button = button;
        this.menu = menu;
    }

    setOpen(isOpen) {
        this.button.setAttribute('aria-expanded', String(isOpen));
        this.menu.classList.toggle('siteMenu-open', isOpen);
    }

    start() {
        this.button.addEventListener('click', () => {
            this.setOpen(this.button.getAttribute('aria-expanded') !== 'true');
        });

        this.menu.addEventListener('click', (event) => {
            if (event.target.closest('a')) {
                this.setOpen(false);
            }
        });
    }
}

class LanguageMenu {
    constructor(details) {
        this.details = details;
    }

    start() {
        document.addEventListener('click', (event) => {
            if (!this.details.contains(event.target)) {
                this.details.open = false;
            }
        });

        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape') {
                this.details.open = false;
            }
        });
    }
}

new SiteMenu(document.getElementById('menuButton'), document.getElementById('siteMenu')).start();

const languageMenu = document.getElementById('languageMenu');
if (languageMenu !== null) {
    new LanguageMenu(languageMenu).start();
}
