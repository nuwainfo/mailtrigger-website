const INBOUND = 'inbound';

/** Draws the state of one letter on one layout of the map. */
class MapView {
    constructor(svg) {
        this.svg = svg;
        this.envelope = svg.querySelector('[data-envelope]');
        this.lines = new Map([...svg.querySelectorAll('[data-line]')].map((path) => [path.dataset.line, path]));
        this.stations = new Map([...svg.querySelectorAll('[data-station]')].map((group) => [group.dataset.station, group]));
        this.details = new Map([...this.stations].map(([name, group]) => {
            return [name, group.querySelector('.routeMap-detail').textContent];
        }));
    }

    reset() {
        this.svg.classList.remove('routeMap-decided');

        for (const [name, group] of this.stations) {
            group.classList.remove('routeMap-chosen', 'routeMap-arrived');
            group.querySelector('.routeMap-detail').textContent = this.details.get(name);
        }
    }

    choose(stations) {
        this.svg.classList.add('routeMap-decided');

        for (const station of stations) {
            this.stations.get(station).classList.add('routeMap-chosen');
        }
    }

    moveEnvelope(line, progress) {
        const path = this.lines.get(line);
        const point = path.getPointAtLength(path.getTotalLength() * progress);

        this.envelope.setAttribute('transform', `translate(${point.x} ${point.y})`);
    }

    arrive(station, result) {
        const group = this.stations.get(station);

        group.classList.add('routeMap-arrived');
        group.querySelector('.routeMap-detail').textContent = result;
    }
}

/** Runs one letter from the inbox, past its rule, to every station on its route. */
class LetterJourney {
    static TRAVEL_MS = 1000;
    static READ_MS = 900;
    static REST_MS = 3200;

    static ease(progress) {
        return progress < 0.5 ? 2 * progress ** 2 : 1 - ((2 - 2 * progress) ** 2) / 2;
    }

    constructor(root) {
        this.root = root;
        this.views = [...root.querySelectorAll('.routeMap')].map((svg) => new MapView(svg));
        this.letters = [...root.querySelectorAll('[data-letter]')];
        this.decision = root.querySelector('#journeyDecision');
        this.result = root.querySelector('#journeyResult');
        this.playback = root.querySelector('#journeyPlayback');
        this.prefersStill = matchMedia('(prefers-reduced-motion: reduce)');

        this.currentRun = 0;
        this.isPlaying = false;
        this.isVisible = false;
    }

    isCurrent(run) {
        return run === this.currentRun;
    }

    wait(milliseconds) {
        return new Promise((resolve) => {
            setTimeout(resolve, milliseconds);
        });
    }

    travel(line, run) {
        return new Promise((resolve) => {
            const startedAt = performance.now();

            const step = (now) => {
                if (!this.isCurrent(run)) {
                    resolve();
                    return;
                }

                const progress = Math.min(Math.max((now - startedAt) / LetterJourney.TRAVEL_MS, 0), 1);
                for (const view of this.views) {
                    view.moveEnvelope(line, LetterJourney.ease(progress));
                }

                if (progress < 1) {
                    requestAnimationFrame(step);
                } else {
                    resolve();
                }
            };

            requestAnimationFrame(step);
        });
    }

    highlight(phase) {
        for (const item of this.decision.querySelectorAll('[data-phase]')) {
            item.classList.toggle('decision-active', item.dataset.phase === phase);
        }
    }

    present(letter) {
        for (const button of this.letters) {
            button.setAttribute('aria-pressed', String(button === letter));
        }

        this.root.querySelector('#journeyRule').textContent = letter.dataset.rule;
        this.root.querySelector('#journeyAction').textContent = letter.dataset.action;

        for (const view of this.views) {
            view.reset();
            view.moveEnvelope(INBOUND, 0);
        }
    }

    deliver(station, result) {
        for (const view of this.views) {
            view.moveEnvelope(station, 1);
            view.arrive(station, result);
        }
    }

    choose(results) {
        for (const view of this.views) {
            view.choose(Object.keys(results));
        }
    }

    async readDecision(results, run) {
        this.highlight('rule');
        await this.wait(LetterJourney.READ_MS);
        if (!this.isCurrent(run)) {
            return;
        }

        this.highlight('action');
        this.choose(results);
        await this.wait(LetterJourney.READ_MS);
    }

    async animate(results, run) {
        await this.travel(INBOUND, run);
        if (!this.isCurrent(run)) {
            return;
        }

        await this.readDecision(results, run);

        for (const [station, result] of Object.entries(results)) {
            await this.travel(station, run);
            if (!this.isCurrent(run)) {
                return;
            }

            this.deliver(station, result);
        }
    }

    /** Resolves to true when the letter reached its last station without being interrupted. */
    async send(letter) {
        this.currentRun += 1;
        const run = this.currentRun;
        const results = JSON.parse(letter.dataset.results);

        this.present(letter);

        if (this.prefersStill.matches) {
            this.choose(results);

            for (const [station, result] of Object.entries(results)) {
                this.deliver(station, result);
            }
        } else {
            await this.animate(results, run);
        }

        return this.isCurrent(run);
    }

    async sendChosen(letter) {
        this.setPlaying(false);

        if (await this.send(letter)) {
            this.result.textContent = Object.values(JSON.parse(letter.dataset.results)).join(', ');
        }
    }

    async playFrom(index) {
        const isFinished = await this.send(this.letters[index]);
        if (!isFinished) {
            return;
        }

        const run = this.currentRun;
        await this.wait(LetterJourney.REST_MS);

        if (this.isPlaying && this.isVisible && this.isCurrent(run)) {
            this.playFrom((index + 1) % this.letters.length);
        }
    }

    setPlaying(isPlaying) {
        this.isPlaying = isPlaying;
        this.playback.textContent = isPlaying ? this.playback.dataset.pause : this.playback.dataset.play;
    }

    resume() {
        const index = this.letters.findIndex((letter) => letter.getAttribute('aria-pressed') === 'true');
        this.playFrom(index);
    }

    start() {
        for (const letter of this.letters) {
            letter.addEventListener('click', () => this.sendChosen(letter));
        }

        if (this.prefersStill.matches) {
            this.send(this.letters[0]);
            return;
        }

        this.playback.hidden = false;
        this.playback.addEventListener('click', () => {
            this.setPlaying(!this.isPlaying);

            if (this.isPlaying) {
                this.resume();
            }
        });

        this.setPlaying(true);

        new IntersectionObserver(([entry]) => {
            const wasVisible = this.isVisible;
            this.isVisible = entry.isIntersecting;

            if (this.isVisible && !wasVisible && this.isPlaying) {
                this.resume();
            }
        }, {threshold: 0.2}).observe(this.root);
    }
}

new LetterJourney(document.getElementById('letterJourney')).start();
