// The build writes routes.js and LanguagePreference.js beside this file when it copies the Worker into the site.
import routeTable from './routes.js';
import {SiteRouter} from './SiteRouter.js';

export default {
    async fetch(request, env) {
        return new SiteRouter(routeTable, env.ASSETS).respond(request);
    },
};
