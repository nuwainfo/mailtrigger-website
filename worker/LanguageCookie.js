/** Remembers the language that a reader picked in the menu. */
export class LanguageCookie {
    static NAME = 'locale';
    static MAX_AGE_SECONDS = 365 * 24 * 60 * 60;

    static serialize(key) {
        return `${LanguageCookie.NAME}=${key}; Path=/; Max-Age=${LanguageCookie.MAX_AGE_SECONDS}; SameSite=Lax; Secure`;
    }
}
