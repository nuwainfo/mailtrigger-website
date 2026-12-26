import assert from 'node:assert/strict';
import {test} from 'node:test';

import {SiteRouter} from '../../worker/SiteRouter.js';

const ROUTES = {
    canonical_host: 'www.mailtrigger.net',
    redirected_hosts: ['mailtrigger.net', 'mailtrigger.app', 'www.mailtrigger.app'],
    default_locale: 'en',
    locales: [
        {key: 'en', path: '/', language: 'en'},
        {key: 'zh-hant', path: '/zh-hant/', language: 'zh-Hant'},
        {key: 'zh-hans', path: '/zh-hans/', language: 'zh-Hans'},
    ],
    translated_pages: ['/', '/blog/'],
    redirects: {},
};

/** Stands in for the files on Pages, which is the only platform service the router uses. */
class PublishedFiles {
    static FILES = new Set(['/', '/blog/', '/terms/', '/zh-hant/', '/robots.txt']);

    async fetch(request) {
        const path = new URL(request.url).pathname;

        return new Response(path, {status: PublishedFiles.FILES.has(path) ? 200 : 404});
    }
}

function visit(url, headers = {}) {
    return new SiteRouter(ROUTES, new PublishedFiles()).respond(new Request(url, {headers}));
}

test('search engines index the official address only', async () => {
    const official = await visit('https://www.mailtrigger.net/');
    assert.equal(official.headers.get('X-Robots-Tag'), null);

    const preview = await visit('https://mailtrigger-website.pages.dev/');
    assert.equal(preview.headers.get('X-Robots-Tag'), 'noindex, nofollow');

    const previewPolicy = await visit('https://mailtrigger-website.pages.dev/robots.txt');
    assert.match(await previewPolicy.text(), /Disallow: \//);
});

test('every other MailTrigger domain leads to the official one and keeps the page', async () => {
    const origins = ['https://mailtrigger.net', 'https://mailtrigger.app', 'https://www.mailtrigger.app', 'http://mailtrigger.net'];

    for (const origin of origins) {
        for (const page of ['/', '/doc', '/blog/?page=2', '/robots.txt']) {
            const response = await visit(origin + page, {'Accept-Language': 'zh-TW'});

            assert.equal(response.status, 301, origin + page);
            assert.equal(response.headers.get('Location'), `https://www.mailtrigger.net${page}`);
        }
    }
});

test('shared addresses follow the browser language of each Chinese region', async () => {
    const expected = {
        'zh-TW,zh;q=0.9': '/zh-hant/',
        'zh-HK': '/zh-hant/',
        'zh-CN,zh;q=0.9': '/zh-hans/',
        'zh-Hans-SG': '/zh-hans/',
    };

    for (const [language, path] of Object.entries(expected)) {
        for (const page of ['', 'blog/']) {
            const address = `https://www.mailtrigger.net/${page}?utm_source=mail`;
            const response = await visit(address, {'Accept-Language': language});

            assert.equal(response.status, 302, language);
            assert.equal(response.headers.get('Location'), `https://www.mailtrigger.net${path}${page}?utm_source=mail`);
        }
    }

    const japanese = await visit('https://www.mailtrigger.net/', {'Accept-Language': 'ja,zh-TW;q=0.5'});
    assert.equal(japanese.status, 200);
});

test('an address with a language, or a page without a translation, stays as it is', async () => {
    const chinese = await visit('https://www.mailtrigger.net/zh-hant/', {'Accept-Language': 'en-US'});
    assert.equal(chinese.status, 200);

    const terms = await visit('https://www.mailtrigger.net/terms/', {'Accept-Language': 'zh-TW'});
    assert.equal(terms.status, 200);
});

test('a forged language choice falls back to the page itself', async () => {
    const response = await visit('https://www.mailtrigger.net/zh-hant/?locale=javascript', {Cookie: 'locale=unknown'});

    assert.equal(response.status, 200);
    assert.equal(response.headers.get('Set-Cookie'), null);
});
