(() => {
    const config = document.currentScript.dataset;
    if (location.hostname !== config.domain || navigator.doNotTrack === '1' || navigator.globalPrivacyControl === true) {
        return;
    }

    const script = document.createElement('script');
    script.src = new URL('script.js', config.endpoint).href;
    script.async = true;
    script.dataset.websiteId = config.websiteId;
    document.head.append(script);
})();
