(function () {
  const audio = document.getElementById("audio");
  const playToggle = document.getElementById("play-toggle");
  const seek = document.getElementById("seek");
  const timeNow = document.getElementById("time-now");
  const timeEnd = document.getElementById("time-end");
  const nowTitle = document.getElementById("now-title");
  const tracks = Array.from(document.querySelectorAll(".track"));

  function fmt(seconds) {
    if (!isFinite(seconds)) return "0:00";
    const s = Math.max(0, Math.floor(seconds));
    const m = Math.floor(s / 60);
    const r = String(s % 60).padStart(2, "0");
    return m + ":" + r;
  }

  function setActive(track) {
    tracks.forEach(function (item) {
      item.classList.toggle("is-active", item === track);
      item.classList.toggle("is-playing", item === track && !audio.paused);
    });
  }

  function loadTrack(track, autoplay) {
    const src = track.getAttribute("data-src");
    const title = track.getAttribute("data-title");
    if (audio.getAttribute("src") !== src) {
      audio.setAttribute("src", src);
      audio.load();
    }
    nowTitle.textContent = title;
    setActive(track);
    if (autoplay) {
      audio.play().catch(function () {});
    }
  }

  tracks.forEach(function (track) {
    const button = track.querySelector(".track-play");
    button.addEventListener("click", function () {
      const same = audio.getAttribute("src") === track.getAttribute("data-src");
      if (same && !audio.paused) {
        audio.pause();
        return;
      }
      loadTrack(track, true);
    });
  });

  playToggle.addEventListener("click", function () {
    if (!audio.getAttribute("src")) {
      loadTrack(tracks[0], true);
      return;
    }
    if (audio.paused) audio.play().catch(function () {});
    else audio.pause();
  });

  audio.addEventListener("play", function () {
    playToggle.textContent = "Pause";
    playToggle.setAttribute("aria-label", "Pause");
    const current = tracks.find(function (track) {
      return track.getAttribute("data-src") === audio.getAttribute("src");
    });
    if (current) setActive(current);
  });

  audio.addEventListener("pause", function () {
    playToggle.textContent = "Play";
    playToggle.setAttribute("aria-label", "Play");
    tracks.forEach(function (track) {
      track.classList.remove("is-playing");
    });
  });

  audio.addEventListener("timeupdate", function () {
    if (!audio.duration) return;
    seek.value = String(Math.round((audio.currentTime / audio.duration) * 1000));
    timeNow.textContent = fmt(audio.currentTime);
    timeEnd.textContent = fmt(audio.duration);
  });

  audio.addEventListener("loadedmetadata", function () {
    timeEnd.textContent = fmt(audio.duration);
  });

  audio.addEventListener("ended", function () {
    const currentIndex = tracks.findIndex(function (track) {
      return track.getAttribute("data-src") === audio.getAttribute("src");
    });
    if (currentIndex >= 0 && currentIndex < tracks.length - 2) {
      loadTrack(tracks[currentIndex + 1], true);
    }
  });

  seek.addEventListener("input", function () {
    if (!audio.duration) return;
    audio.currentTime = (Number(seek.value) / 1000) * audio.duration;
  });

  function tryImage(img, stem, ext, next) {
    const probe = new Image();
    probe.onload = function () {
      img.src = probe.src;
      img.hidden = false;
      img.closest(".sketch-plate").classList.add("has-image");
    };
    probe.onerror = function () {
      if (next) next();
    };
    probe.src = "images/sketches/" + stem + "." + ext;
  }

  document.querySelectorAll(".sketch-plate").forEach(function (plate) {
    const stem = plate.getAttribute("data-sketch");
    const img = plate.querySelector("img");
    tryImage(img, stem, "png", function () {
      tryImage(img, stem, "jpg", function () {
        plate.classList.add("is-missing");
      });
    });
  });
})();
