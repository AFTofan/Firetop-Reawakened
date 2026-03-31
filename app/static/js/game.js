(() => {
    const STORAGE_AUDIO_ENABLED = "firetop.audio.enabled";
    const STORAGE_AUDIO_VOLUME = "firetop.audio.volume";
    const STORAGE_SFX_ENABLED = "firetop.sfx.enabled";

    document.addEventListener("DOMContentLoaded", () => {
        initSceneFade();
        initImageFade();
        initSuggestionChips();
        initSceneForms();
        initAmbientAudio();
        initUiSounds();
        initStateSounds();
        initParticles();
    });

    function initSceneFade() {
        const stage = document.querySelector(".fade-stage");
        if (!stage) return;

        requestAnimationFrame(() => {
            stage.classList.add("is-visible");
            playSfx("sfx-transition", 0.28);
        });
    }

    function initImageFade() {
        const images = document.querySelectorAll(".js-fade-image");
        images.forEach((img) => {
            if (img.complete) {
                img.classList.add("is-loaded");
            } else {
                img.addEventListener(
                    "load",
                    () => img.classList.add("is-loaded"),
                    { once: true }
                );
                img.addEventListener(
                    "error",
                    () => img.classList.add("is-loaded"),
                    { once: true }
                );
            }
        });
    }

    function initSuggestionChips() {
        const input = document.querySelector("#text_action");
        const chips = document.querySelectorAll(".suggestion-chip");
        if (!chips.length) return;

        chips.forEach((chip) => {
            chip.addEventListener("click", () => {
                const value =
                    chip.getAttribute("data-suggestion") ||
                    chip.textContent.trim();

                if (input) {
                    input.value = value;
                    input.focus();
                    input.setSelectionRange(input.value.length, input.value.length);
                }

                playSfx("sfx-click", 0.2);
            });
        });
    }

  function initSceneForms() {
    const stage = document.querySelector(".fade-stage");
    const forms = document.querySelectorAll(".js-scene-form");
    const overlay = document.getElementById("loading-overlay");
    const loadingText = document.getElementById("loading-text");

    const loadingMessages = [
        "Ink gathers. Smoke thickens. The mountain remembers.",
        "Ancient passages shift in the dark beneath Firetop.",
        "Runes burn faintly as the next vision takes shape.",
        "The parchment drinks the scene before revealing it.",
        "A new chamber stirs beyond the black stone."
    ];

    forms.forEach((form) => {
        form.addEventListener("submit", () => {
            playSfx("sfx-click", 0.3);

            if (stage) {
                stage.classList.remove("is-visible");
                stage.classList.add("is-leaving");
            }

            if (overlay) {
                const randomMessage =
                    loadingMessages[Math.floor(Math.random() * loadingMessages.length)];

                if (loadingText) {
                    loadingText.textContent = randomMessage;
                }

                document.body.classList.add("is-loading");
                overlay.classList.add("is-active");
                overlay.setAttribute("aria-hidden", "false");
            }
        });
    });
}

    function initAmbientAudio() {
        const button = document.getElementById("audio-toggle");
        const audio = document.getElementById("ambient-audio");

        if (!button || !audio) return;

        const label = button.querySelector(".sound-toggle__label");
        const savedEnabled = localStorage.getItem(STORAGE_AUDIO_ENABLED);
        const savedVolume = localStorage.getItem(STORAGE_AUDIO_VOLUME);

        let enabled = savedEnabled === "true";
        audio.volume = savedVolume ? Number(savedVolume) : 0.35;

        updateAudioUi();

        button.addEventListener("click", async () => {
            enabled = !enabled;
            localStorage.setItem(STORAGE_AUDIO_ENABLED, String(enabled));

            if (enabled) {
                try {
                    audio.currentTime = 0;
                    await audio.play();
                    playSfx("sfx-click", 0.2);
                } catch (err) {
                    enabled = false;
                    localStorage.setItem(STORAGE_AUDIO_ENABLED, "false");
                    console.warn("Ambient audio failed to play.", err);
                }
            } else {
                audio.pause();
                playSfx("sfx-click", 0.2);
            }

            updateAudioUi();
        });

        document.addEventListener("visibilitychange", () => {
            if (document.hidden) {
                audio.pause();
            } else if (enabled) {
                audio.play().catch(() => {});
            }
        });

        function updateAudioUi() {
            button.classList.toggle("is-on", enabled);
            button.setAttribute("aria-pressed", enabled ? "true" : "false");

            if (label) {
                label.textContent = enabled ? "Ambience On" : "Ambience Off";
            }
        }
    }

    function initUiSounds() {
        if (localStorage.getItem(STORAGE_SFX_ENABLED) === null) {
            localStorage.setItem(STORAGE_SFX_ENABLED, "true");
        }

        const interactive = document.querySelectorAll(
            "button, .choice-button, .suggestion-chip, .minor-button, .cta-button"
        );

        interactive.forEach((el) => {
            el.addEventListener("mouseenter", () => {
                playSfx("sfx-hover", 0.06);
            });
        });
    }

    function initStateSounds() {
        const body = document.body;

        if (body.classList.contains("state-event")) {
            setTimeout(() => {
                playSfx("sfx-event", 0.45);
            }, 220);
        }

        if (body.classList.contains("state-death")) {
            setTimeout(() => {
                playSfx("sfx-event", 0.55);
            }, 260);
        }
    }

    function playSfx(id, volume = 0.35) {
        const enabled = localStorage.getItem(STORAGE_SFX_ENABLED);
        if (enabled === "false") return;

        const el = document.getElementById(id);
        if (!el) return;

        try {
            el.pause();
            el.currentTime = 0;
            el.volume = volume;
            const playPromise = el.play();
            if (playPromise && typeof playPromise.catch === "function") {
                playPromise.catch(() => {});
            }
        } catch (e) {
            // ignore audio errors silently
        }
    }

    function initParticles() {
        const canvas = document.getElementById("particle-canvas");
        if (!canvas) return;

        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        let width = 0;
        let height = 0;
        let particles = [];
        const particleCount = window.innerWidth < 900 ? 42 : 78;

        function resize() {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
            particles = Array.from({ length: particleCount }, createParticle);
        }

        function createParticle() {
            const lowZone = Math.random() > 0.5;
            return {
                x: Math.random() * width,
                y: lowZone
                    ? height * (0.58 + Math.random() * 0.38)
                    : Math.random() * height,
                r: 0.6 + Math.random() * 1.8,
                a: 0.08 + Math.random() * 0.24,
                vx: -0.12 + Math.random() * 0.24,
                vy: -0.18 - Math.random() * 0.22
            };
        }

        function step() {
            ctx.clearRect(0, 0, width, height);

            for (const p of particles) {
                p.x += p.vx;
                p.y += p.vy;

                if (p.y < -8 || p.x < -20 || p.x > width + 20) {
                    p.x = Math.random() * width;
                    p.y = height + Math.random() * 40;
                    p.r = 0.6 + Math.random() * 1.8;
                    p.a = 0.08 + Math.random() * 0.24;
                    p.vx = -0.12 + Math.random() * 0.24;
                    p.vy = -0.18 - Math.random() * 0.22;
                }

                ctx.beginPath();
                ctx.fillStyle = `rgba(230, 220, 200, ${p.a})`;
                ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
                ctx.fill();
            }

            requestAnimationFrame(step);
        }

        resize();
        step();
        window.addEventListener("resize", resize);
    }
})();