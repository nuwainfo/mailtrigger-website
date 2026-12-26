import {LanguageCookie} from './LanguageCookie.js';
import {LanguagePreference} from './LanguagePreference.js';

/** Serves the built site: languages, permanent redirects, saved addresses and search visibility. */
export class SiteRouter {
    static LOCALE_PARAMETER = 'locale';
    static PAGE_ENDING = /(?<=\/)index\.html$|\.html$/;
    static HEADERS = {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'SAMEORIGIN',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
    };

    static redirect(target, status, headers = {}) {
        return new Response(null, {status, headers: {Location: target.href, ...headers}});
    }

    constructor(routeTable, assets) {
        this.routeTable = routeTable;
        this.assets = assets;
        this.translatedPages = new Set(routeTable.translated_pages);
        this.languages = new LanguagePreference(routeTable.language_preference);
    }

    isCanonical(url) {
        return url.hostname === this.routeTable.canonical_host;
    }

    isRedirected(url) {
        return this.routeTable.redirected_hosts.includes(url.hostname);
    }

    chooseLocale(url) {
        const locale = url.searchParams.get(SiteRouter.LOCALE_PARAMETER);
        if (!Object.hasOwn(this.routeTable.locale_paths, locale)) {
            return null;
        }

        const target = new URL(url);
        target.searchParams.delete(SiteRouter.LOCALE_PARAMETER);

        return SiteRouter.redirect(target, 302, {
            'Set-Cookie': LanguageCookie.serialize(locale),
            'Cache-Control': 'private, no-store',
        });
    }

    /** Addresses without a language prefix are shared between readers, so each reader gets their own language. */
    redirectToLanguage(url, request) {
        if (!this.translatedPages.has(url.pathname)) {
            return null;
        }

        const locale = this.languages.chooseFromHeaders(request.headers, LanguageCookie.NAME);
        const path = this.routeTable.locale_paths[locale];
        if (path === '/') {
            return null;
        }

        const target = new URL(url);
        target.pathname = path + url.pathname.slice(1);

        return SiteRouter.redirect(target, 302, {'Cache-Control': 'private, no-store'});
    }

    redirectPermanently(url) {
        const target = new URL(url);

        if (this.isRedirected(url)) {
            target.protocol = 'https:';
            target.hostname = this.routeTable.canonical_host;

            return SiteRouter.redirect(target, 301);
        }

        if (Object.hasOwn(this.routeTable.redirects, url.pathname)) {
            target.pathname = this.routeTable.redirects[url.pathname];

            return SiteRouter.redirect(target, 301);
        }

        return null;
    }

    /** Pages stores a page without its .html ending. The documentation keeps the full addresses that readers saved. */
    serve(url, request) {
        const path = url.pathname.replace(SiteRouter.PAGE_ENDING, '');

        return this.assets.fetch(new Request(new URL(path + url.search, url.origin), request));
    }

    async route(url, request) {
        const redirect = this.redirectPermanently(url);
        if (redirect !== null) {
            return redirect;
        }

        if (!this.isCanonical(url) && url.pathname === '/robots.txt') {
            return new Response('User-agent: *\nDisallow: /\n', {headers: {'Content-Type': 'text/plain; charset=utf-8'}});
        }

        return this.chooseLocale(url)
            ?? this.redirectToLanguage(url, request)
            ?? this.serve(url, request);
    }

    async respond(request) {
        const url = new URL(request.url);
        const response = await this.route(url, request);

        const headers = new Headers(response.headers);
        for (const [name, value] of Object.entries(SiteRouter.HEADERS)) {
            headers.set(name, value);
        }

        if (!this.isCanonical(url)) {
            headers.set('X-Robots-Tag', 'noindex, nofollow');
        }

        return new Response(response.body, {status: response.status, headers});
    }
}
