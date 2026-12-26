/** Remembers the language a reader picked, and otherwise follows the browser. */
export class LocalePreference {
    static COOKIE = 'locale';
    static MAX_AGE_SECONDS = 365 * 24 * 60 * 60;
    static SIMPLIFIED = /^zh-(hans|cn|sg|my)\b/i;

    constructor(locales, defaultLocale) {
        this.locales = new Map(locales.map((locale) => [locale.key, locale]));
        this.defaultLocale = defaultLocale;
    }

    find(key) {
        return this.locales.get(key) ?? null;
    }

    fromBrowser(acceptLanguage) {
        const preferred = acceptLanguage.split(',')[0].split(';')[0].trim();
        if (LocalePreference.SIMPLIFIED.test(preferred)) {
            return this.locales.get('zh-hans');
        }

        if (/^zh\b/i.test(preferred)) {
            return this.locales.get('zh-hant');
        }

        return this.locales.get(this.defaultLocale);
    }

    fromRequest(request) {
        const cookies = request.headers.get('Cookie') ?? '';
        const saved = cookies.match(new RegExp(`(?:^|;\\s*)${LocalePreference.COOKIE}=([a-z-]+)`));
        const locale = saved === null ? null : this.find(saved[1]);

        return locale ?? this.fromBrowser(request.headers.get('Accept-Language') ?? '');
    }

    serialize(locale) {
        return `${LocalePreference.COOKIE}=${locale.key}; Path=/; Max-Age=${LocalePreference.MAX_AGE_SECONDS}; SameSite=Lax; Secure`;
    }
}
