/* TactiBeat progressive enhancement: floating pill header, scroll rhythm, interactive previews & lightbox. */
(function () {
  "use strict";

  var docEl = document.documentElement;
  docEl.classList.add("js");

  var reducedMotion =
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 1. Floating Pill Header & Scroll Progress Back-to-Top Ring */
  var header = document.querySelector(".site-header");
  var hero = document.querySelector(".home-hero");
  var headerCTA = header && header.querySelector(".header-cta");
  var wideLayout = window.matchMedia("(min-width: 981px)");
  var backToTop = document.getElementById("back-to-top");
  var ring = backToTop ? backToTop.querySelector(".ring-progress") : null;
  var RING_CIRCUMFERENCE = 125.66;
  var scrollTicking = false;

  function updateScrollChrome() {
    scrollTicking = false;
    var y = window.scrollY || window.pageYOffset || 0;
    if (header) {
      header.dataset.scrolled = y > 24 ? "true" : "false";
      var pastHero = hero && hero.getBoundingClientRect().bottom <= 80;
      if (headerCTA) {
        var showCTA = Boolean(pastHero && wideLayout.matches);
        header.dataset.pastHero = String(showCTA);
        headerCTA.tabIndex = showCTA ? 0 : -1;
      }
    }
    if (backToTop) {
      var maxScroll = Math.max(
        1,
        document.documentElement.scrollHeight - window.innerHeight
      );
      var progress = Math.min(1, Math.max(0, y / maxScroll));
      backToTop.classList.toggle("is-visible", y > 420);
      if (ring) {
        ring.style.strokeDashoffset = String(
          (RING_CIRCUMFERENCE * (1 - progress)).toFixed(2)
        );
      }
    }
  }

  function scheduleScrollChrome() {
    if (!scrollTicking) {
      scrollTicking = true;
      window.requestAnimationFrame(updateScrollChrome);
    }
  }

  window.addEventListener("scroll", scheduleScrollChrome, { passive: true });
  window.addEventListener("resize", scheduleScrollChrome, { passive: true });
  updateScrollChrome();

  if (backToTop) {
    backToTop.addEventListener("click", function () {
      window.scrollTo({
        top: 0,
        behavior: reducedMotion ? "auto" : "smooth",
      });
    });
  }

  /* 2. Scroll Reveal Choreography */
  var revealItems = Array.prototype.slice.call(
    document.querySelectorAll("[data-reveal]")
  );

  if (revealItems.length) {
    if (reducedMotion || !("IntersectionObserver" in window)) {
      revealItems.forEach(function (el) {
        el.classList.add("is-visible");
      });
    } else {
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.1, rootMargin: "0px 0px -32px 0px" }
      );
      revealItems.forEach(function (el) {
        observer.observe(el);
      });
    }
  }

  function watchVisibility(element, callback) {
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        callback(entries[0].isIntersecting);
      }).observe(element);
    } else {
      callback(true);
    }
  }

  function vibrate(milliseconds) {
    if (typeof navigator.vibrate === "function") {
      try { navigator.vibrate(milliseconds); } catch (_) {}
    }
  }

  /* 3. Hero Sound-to-Touch Pulse Visualizer */
  var heroStage = document.querySelector(".acoustic-stage");
  if (heroStage) {
    var heroBars = Array.prototype.slice.call(
      heroStage.querySelectorAll(".hero-pulse-bar")
    );
    var heroToggle = heroStage.querySelector("[data-hero-toggle]");
    var heroToggleLabel = heroStage.querySelector("[data-hero-toggle-label]");
    var heroButtons = Array.from(heroStage.querySelectorAll("[data-hero-mode]"));
    var heroPulse = heroStage.querySelector("[data-hero-pulse]");
    var ripple = heroStage.querySelector(".acoustic-ripple");
    var heroPlaying = !reducedMotion;
    var heroInView = false;
    var heroPreset = 0;
    var heroStep = 0;
    var heroTimer;
    var rippleTimer;

    var heroPatterns = [
      heroBars.map(function (bar) { return Number(bar.style.getPropertyValue("--bar-h")); }),
      [1, 0.76, 0.24, 0.14, 0.14, 0.90, 0.66, 0.20, 0.14, 0.14,
        1, 0.78, 0.26, 0.14, 0.14, 0.88, 0.62, 0.20, 0.14, 0.14],
    ];

    function syncHeroToggle() {
      heroStage.dataset.playing = heroPlaying ? "true" : "false";
      if (heroToggle) {
        heroToggle.setAttribute("aria-pressed", heroPlaying ? "true" : "false");
        if (heroToggleLabel) {
          heroToggleLabel.textContent = heroPlaying
            ? heroToggle.dataset.pauseLabel || ""
            : heroToggle.dataset.playLabel || "";
        }
      }
    }

    function renderHeroBars() {
      var pattern = heroPatterns[heroPreset];
      heroBars.forEach(function (bar, i) {
        bar.style.setProperty("--bar-h", pattern[i].toFixed(2));
        bar.classList.toggle("is-hit", i === heroStep);
      });
    }

    function scheduleHero() {
      window.clearInterval(heroTimer);
      if (!heroPlaying || !heroInView || document.hidden) return;
      heroTimer = window.setInterval(function () {
        heroStep = (heroStep + 1) % heroBars.length;
        renderHeroBars();
      }, heroPreset === 0 ? 155 : 185);
    }

    function showRipple(event, feedback) {
      var bounds = heroStage.getBoundingClientRect();
      var x = event ? event.clientX - bounds.left : bounds.width / 2;
      var y = event ? event.clientY - bounds.top : bounds.height / 2;
      ripple.style.setProperty("--ripple-x", x + "px");
      ripple.style.setProperty("--ripple-y", y + "px");
      ripple.classList.remove("is-pulsing");
      void ripple.offsetWidth;
      ripple.classList.add("is-pulsing");
      window.clearTimeout(rippleTimer);
      rippleTimer = window.setTimeout(function () {
        ripple.classList.remove("is-pulsing");
      }, 620);
      if (feedback) vibrate(heroPreset === 0 ? 18 : 34);
    }

    syncHeroToggle();
    renderHeroBars();

    if (heroToggle) {
      heroToggle.addEventListener("click", function () {
        heroPlaying = !heroPlaying;
        syncHeroToggle();
        scheduleHero();
      });
    }

    heroButtons.forEach(function (button, index) {
      button.addEventListener("click", function () {
        heroPreset = index;
        heroStep = 0;
        heroStage.dataset.heroPreset = String(index);
        heroButtons.forEach(function (item) {
          item.setAttribute("aria-pressed", String(item === button));
        });
        renderHeroBars();
        scheduleHero();
        showRipple(null, false);
      });
    });

    if (heroPulse) {
      heroPulse.addEventListener("click", function () { showRipple(null, true); });
    }
    heroStage.addEventListener("click", function (event) {
      if (!event.target.closest("button, a")) showRipple(event, true);
    });
    watchVisibility(heroStage, function (visible) {
      heroInView = visible;
      heroStage.dataset.inView = String(visible);
      scheduleHero();
    });
    document.addEventListener("visibilitychange", scheduleHero);
  }

  /* 4. Interactive 3-Mode Sticky Showcase */
  var modeShowcase = document.querySelector("[data-mode-showcase]");
  if (modeShowcase) {
    var steps = Array.prototype.slice.call(
      modeShowcase.querySelectorAll("[data-mode-index]")
    );
    var slides = Array.prototype.slice.call(
      modeShowcase.querySelectorAll("[data-stage-index]")
    );
    var dots = Array.prototype.slice.call(
      modeShowcase.querySelectorAll("[data-dot-index]")
    );
    var stageBox = modeShowcase.querySelector(".mode-stage");
    var activeMode = 0;
    var manualLockUntil = 0;
    var manualLockTimer;
    var modeObserver;
    var modeCandidates = new Set();

    function setActiveMode(index) {
      // Do not hide a screenshot that currently holds keyboard focus.
      var focused = slides[activeMode].contains(document.activeElement);
      if (index !== activeMode && focused) {
        (steps[index].querySelector("button")).focus({ preventScroll: true });
      }
      activeMode = Math.max(0, Math.min(steps.length - 1, index));
      if (stageBox) {
        stageBox.dataset.activeMode = steps[activeMode].dataset.modeKey;
      }
      steps.forEach(function (step, idx) {
        var on = idx === activeMode;
        step.classList.toggle("is-active", on);
        var btn = step.querySelector("button");
        if (btn) btn.setAttribute("aria-pressed", on ? "true" : "false");
      });
      slides.forEach(function (slide, idx) {
        var on = idx === activeMode;
        slide.classList.toggle("is-active", on);
        slide.setAttribute("aria-hidden", on ? "false" : "true");
        slide.inert = !on;
      });
      dots.forEach(function (dot, idx) {
        var on = idx === activeMode;
        dot.classList.toggle("is-active", on);
        dot.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }

    function syncScrolledMode() {
      if (!wideLayout.matches || Date.now() < manualLockUntil ||
          document.querySelector(".screen-lightbox[open]")) return;
      var center = window.innerHeight / 2;
      var distance = Infinity;
      var next = activeMode;
      modeCandidates.forEach(function (step) {
        var rect = step.getBoundingClientRect();
        var delta = Math.abs((rect.top + rect.bottom) / 2 - center);
        if (delta < distance) {
          next = Number(step.dataset.modeIndex);
          distance = delta;
        }
      });
      if (next !== activeMode && !slides[activeMode].contains(document.activeElement)) {
        setActiveMode(next);
      }
    }

    function observeModes() {
      if (modeObserver) modeObserver.disconnect();
      modeCandidates.clear();
      if (!wideLayout.matches) return;
      // IntersectionObserver percentages resolve against width, not height.
      var inset = -Math.round(window.innerHeight * 0.38);
      modeObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) modeCandidates.add(entry.target);
          else modeCandidates.delete(entry.target);
        });
        syncScrolledMode();
      }, { rootMargin: inset + "px 0px", threshold: 0.05 });
      steps.forEach(function (step) { modeObserver.observe(step); });
    }

    function chooseMode(index) {
      manualLockUntil = Date.now() + 2500;
      window.clearTimeout(manualLockTimer);
      if (modeObserver) manualLockTimer = window.setTimeout(syncScrolledMode, 2500);
      setActiveMode(index);
    }

    steps.forEach(function (step, idx) {
      step.addEventListener("click", function () {
        chooseMode(idx);
      });
    });

    dots.forEach(function (dot, idx) {
      dot.addEventListener("click", function () {
        chooseMode(idx);
      });
    });

    setActiveMode(0);
    if (!reducedMotion && "IntersectionObserver" in window) {
      observeModes();
      window.addEventListener("resize", observeModes, { passive: true });
    }
  }

  /* 5. Interactive 6-Preset Haptic Feel Lab */
  var tuningSection = document.querySelector("[data-feel-lab]");
  if (tuningSection) {
    var chips = Array.prototype.slice.call(
      tuningSection.querySelectorAll("[data-preset-index]")
    );
    var beats = Array.prototype.slice.call(
      tuningSection.querySelectorAll(".feel-beat")
    );
    var nameEl = tuningSection.querySelector("[data-feel-name]");
    var hintEl = tuningSection.querySelector("[data-feel-hint]");
    var feelCard = tuningSection.querySelector(".feel-lab");
    var tuningStage = tuningSection.querySelector(".tuning-stage");
    var pulseBtn = tuningSection.querySelector("[data-feel-pulse]");
    var playBtn = tuningSection.querySelector("[data-feel-play]");
    var soundBtn = tuningSection.querySelector("[data-feel-sound]");
    var meterFills = Array.prototype.slice.call(
      tuningSection.querySelectorAll("[data-feel-meter]")
    );
    var meterValues = Array.prototype.slice.call(
      tuningSection.querySelectorAll("[data-feel-value]")
    );

    var PRESETS = [
      {
        accent: "#6d4aff",
        glow: "rgba(109, 74, 255, 0.22)",
        metrics: [72, 62, 64],
        freq: 92,
        dur: 0.08,
        vib: 20,
        pattern: [0.92, 0.22, 0.45, 0.18, 0.78, 0.24, 0.42, 0.2, 0.94, 0.22, 0.5, 0.18, 0.76, 0.26, 0.46, 0.22],
      },
      {
        accent: "#4f32d5",
        glow: "rgba(79, 50, 213, 0.28)",
        metrics: [92, 46, 38],
        freq: 56,
        dur: 0.12,
        vib: 36,
        pattern: [1.0, 0.72, 0.22, 0.14, 0.88, 0.6, 0.18, 0.14, 1.0, 0.74, 0.24, 0.14, 0.84, 0.54, 0.2, 0.14],
      },
      {
        accent: "#419fe2",
        glow: "rgba(65, 159, 226, 0.26)",
        metrics: [80, 42, 86],
        freq: 118,
        dur: 0.065,
        vib: 24,
        pattern: [0.98, 0.12, 0.12, 0.12, 0.84, 0.12, 0.12, 0.12, 0.98, 0.12, 0.12, 0.12, 0.86, 0.12, 0.26, 0.12],
      },
      {
        accent: "#12b3d6",
        glow: "rgba(18, 179, 214, 0.26)",
        metrics: [64, 78, 94],
        freq: 185,
        dur: 0.045,
        vib: 14,
        pattern: [0.84, 0.34, 0.68, 0.28, 0.9, 0.4, 0.72, 0.24, 0.86, 0.38, 0.76, 0.3, 0.92, 0.44, 0.66, 0.32],
      },
      {
        accent: "#8b5cff",
        glow: "rgba(139, 92, 255, 0.24)",
        metrics: [52, 86, 34],
        freq: 132,
        dur: 0.055,
        vib: 12,
        pattern: [0.52, 0.46, 0.58, 0.48, 0.62, 0.5, 0.56, 0.44, 0.58, 0.48, 0.64, 0.52, 0.6, 0.46, 0.54, 0.46],
      },
      {
        accent: "#3a7fe8",
        glow: "rgba(58, 127, 232, 0.24)",
        metrics: [60, 68, 56],
        freq: 156,
        dur: 0.09,
        vib: 18,
        pattern: [0.36, 0.52, 0.72, 0.84, 0.76, 0.58, 0.44, 0.38, 0.48, 0.68, 0.86, 0.9, 0.72, 0.56, 0.42, 0.32],
      },
    ];

    var currentPreset = 0;
    var playhead = 0;
    var labPlaying = !reducedMotion;
    var soundEnabled = false;
    var audioCtx = null;
    var pulseTimer = null;
    var haloTimer;
    var labInView = false;

    function pulseTuningStage() {
      if (reducedMotion || !tuningStage) return;
      tuningStage.classList.add("is-beat");
      window.clearTimeout(haloTimer);
      haloTimer = window.setTimeout(function () {
        tuningStage.classList.remove("is-beat");
      }, 220);
    }

    function playTone(strength) {
      if (!soundEnabled) return;
      try {
        var Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return;
        if (!audioCtx) audioCtx = new Ctx();
        if (audioCtx.state === "suspended") audioCtx.resume().catch(function () {});
        var p = PRESETS[currentPreset];
        var osc = audioCtx.createOscillator();
        var gain = audioCtx.createGain();
        var now = audioCtx.currentTime;
        osc.type = currentPreset === 3 ? "triangle" : "sine";
        osc.frequency.setValueAtTime(p.freq * (0.9 + strength * 0.25), now);
        osc.frequency.exponentialRampToValueAtTime(Math.max(36, p.freq * 0.55), now + p.dur);
        gain.gain.setValueAtTime(0.0001, now);
        gain.gain.linearRampToValueAtTime(Math.min(0.18, strength * 0.16), now + 0.008);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + p.dur);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now);
        osc.stop(now + p.dur + 0.01);
      } catch (_) {}
    }

    function triggerPulseFeedback() {
      var p = PRESETS[currentPreset];
      if (feelCard) {
        feelCard.classList.remove("is-pulsing");
        void feelCard.offsetWidth;
        feelCard.classList.add("is-pulsing");
        window.clearTimeout(pulseTimer);
        pulseTimer = window.setTimeout(function () {
          feelCard.classList.remove("is-pulsing");
        }, 220);
      }
      pulseTuningStage();
      vibrate(p.vib);
      playTone(0.95);
    }

    function syncLabPlayButton() {
      if (!playBtn) return;
      playBtn.setAttribute("aria-pressed", labPlaying ? "true" : "false");
      playBtn.textContent = labPlaying
        ? playBtn.dataset.pauseLabel || ""
        : playBtn.dataset.playLabel || "";
    }

    function applyPreset(index, fromUser) {
      currentPreset = Math.max(0, Math.min(PRESETS.length - 1, index));
      var p = PRESETS[currentPreset];
      tuningSection.style.setProperty("--preset-accent", p.accent);
      tuningSection.style.setProperty("--preset-glow", p.glow);

      chips.forEach(function (chip, idx) {
        var selected = idx === currentPreset;
        chip.setAttribute("aria-pressed", selected ? "true" : "false");
        if (selected) {
          if (nameEl) nameEl.textContent = chip.textContent.trim();
          if (hintEl && chip.dataset.hint) hintEl.textContent = chip.dataset.hint;
        }
      });

      p.metrics.forEach(function (val, idx) {
        if (meterFills[idx]) {
          meterFills[idx].style.setProperty("--meter", val + "%");
        }
        if (meterValues[idx]) {
          meterValues[idx].textContent = val + "%";
        }
      });

      if (fromUser) triggerPulseFeedback();
      renderBeats();
    }

    function renderBeats() {
      var pattern = PRESETS[currentPreset].pattern;
      beats.forEach(function (beat, idx) {
        var h = pattern[idx] || 0.2;
        var active = labPlaying && idx === playhead;
        var scaled = active ? Math.min(1, h + 0.12) : h;
        beat.style.setProperty("--beat-h", scaled.toFixed(2));
        beat.classList.toggle("is-now", active);
      });
    }

    chips.forEach(function (chip, idx) {
      chip.addEventListener("click", function () {
        applyPreset(idx, true);
      });
    });

    if (pulseBtn) {
      pulseBtn.addEventListener("click", triggerPulseFeedback);
    }

    if (playBtn) {
      playBtn.addEventListener("click", function () {
        labPlaying = !labPlaying;
        syncLabPlayButton();
        renderBeats();
      });
    }

    if (soundBtn) {
      soundBtn.addEventListener("click", function () {
        soundEnabled = !soundEnabled;
        soundBtn.setAttribute("aria-pressed", soundEnabled ? "true" : "false");
        if (soundEnabled) playTone(0.8);
      });
    }

    syncLabPlayButton();
    applyPreset(0, false);
    watchVisibility(feelCard, function (visible) { labInView = visible; });

    window.setInterval(function () {
      if (!labPlaying || !labInView || document.hidden) return;
      playhead = (playhead + 1) % beats.length;
      renderBeats();
      var val = PRESETS[currentPreset].pattern[playhead];
      if (val >= 0.78) pulseTuningStage();
      if (soundEnabled && val >= 0.72) playTone(val);
    }, 175);
  }

  /* 6. Accessible Screenshot Lightbox (<dialog>) */
  var screenLinks = Array.prototype.slice.call(
    document.querySelectorAll(".screen-link, .tuning-image")
  );
  if (screenLinks.length && typeof HTMLDialogElement !== "undefined") {
    var dialog = document.createElement("dialog");
    dialog.className = "screen-lightbox";
    dialog.setAttribute("aria-labelledby", "lightbox-caption");
    dialog.innerHTML =
      '<div class="lightbox-inner">' +
      '<button type="button" class="lightbox-close" autofocus>&times;</button>' +
      '<figure class="lightbox-figure"><img class="lightbox-img" alt=""><figcaption id="lightbox-caption" class="lightbox-caption"></figcaption></figure>' +
      "</div>";
    document.body.appendChild(dialog);

    var lbImg = dialog.querySelector(".lightbox-img");
    var lbCap = dialog.querySelector(".lightbox-caption");
    var lbClose = dialog.querySelector(".lightbox-close");
    var lastTrigger;
    var footer = document.querySelector(".site-footer");
    lbClose.setAttribute("aria-label", footer?.dataset.closeLabel || "Close");

    lbClose.addEventListener("click", function () {
      dialog.close();
    });
    dialog.addEventListener("click", function (e) {
      if (e.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", function () {
      if (lastTrigger) lastTrigger.focus({ preventScroll: true });
    });

    screenLinks.forEach(function (anchor) {
      anchor.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        var img = anchor.querySelector("img");
        if (!img) return;
        e.preventDefault();
        lastTrigger = anchor;
        lbImg.src = anchor.getAttribute("href") || img.src;
        lbImg.alt = img.alt || "";
        lbCap.textContent = img.alt || "";
        dialog.showModal();
      });
    });
  }
})();
