(function () {
  const themeToggle = document.getElementById("theme-toggle");
  function getCurrentTheme() {
    return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }
  function updateThemeButton(theme) {
    if (!themeToggle) return;
    const isDark = theme === "dark";
    const icon = themeToggle.querySelector(".theme-icon");
    const label = themeToggle.querySelector(".theme-label");
    if (icon) icon.textContent = isDark ? "☀️" : "🌙";
    if (label) label.textContent = isDark ? "Light" : "Dark";
    themeToggle.setAttribute("aria-label", isDark ? "Switch to light theme" : "Switch to dark theme");
    themeToggle.setAttribute("aria-pressed", String(isDark));
  }
  function applyTheme(theme, persist) {
    const next = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", next);
    document.documentElement.style.colorScheme = next;
    updateThemeButton(next);
    if (persist) {
      try { localStorage.setItem("meditrack-theme", next); } catch (_) {}
    }
  }
  applyTheme(getCurrentTheme(), false);
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      applyTheme(getCurrentTheme() === "dark" ? "light" : "dark", true);
    });
  }
  if (window.matchMedia) {
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const onSchemeChange = function (e) {
      try {
        if (localStorage.getItem("meditrack-theme")) return;
      } catch (_) {}
      applyTheme(e.matches ? "dark" : "light", false);
    };
    if (media.addEventListener) {
      media.addEventListener("change", onSchemeChange);
    } else if (media.addListener) {
      media.addListener(onSchemeChange);
    }
  }

  const button = document.getElementById("enable-notifications");
  const schedule = document.getElementById("notification-data");
  if (!button || !schedule) return;

  if (!("Notification" in window)) {
    button.disabled = true;
    button.textContent = "Browser alerts unavailable";
    return;
  }

  const reminders = JSON.parse(schedule.textContent);
  const sent = new Set();
  const sending = new Set();
  let worker;

  async function showAlert(title, options) {
    if ("serviceWorker" in navigator) {
      try {
        worker ??= navigator.serviceWorker.register(button.dataset.workerUrl, {
          scope: window.location.pathname
        }).then(() => navigator.serviceWorker.ready);
        const registration = await worker;
        await registration.showNotification(title, options);
        return;
      } catch (_) {
        // Some desktop browsers can show alerts even if service workers are disabled.
      }
    }
    new Notification(title, options);
  }

  async function checkReminders() {
    if (Notification.permission !== "granted") return;
    const now = Date.now();
    for (const item of reminders) {
      if (now < item.dueAt || now >= item.dueAt + 60000) continue;
      const key = "meditrack-reminder-" + item.id + "-" + item.dueAt;
      if (sent.has(key) || sending.has(key)) continue;
      try {
        if (sessionStorage.getItem(key)) continue;
      } catch (_) {}

      sending.add(key);
      try {
        await showAlert("Medicine reminder: " + item.name, {
          body: item.dosage + " · Scheduled for " + item.time + " IST",
          tag: key
        });
        sent.add(key);
        try { sessionStorage.setItem(key, "sent"); } catch (_) {}
      } catch (_) {
        // Keep this dose eligible for the next check if the browser could not show it.
      } finally {
        sending.delete(key);
      }
    }
  }

  function startChecking() {
    button.textContent = "Browser alerts enabled";
    button.disabled = true;
    checkReminders();
    window.setInterval(checkReminders, 15000);
    document.addEventListener("visibilitychange", checkReminders);
  }

  if (Notification.permission === "granted") {
    startChecking();
  } else {
    button.addEventListener("click", async function () {
      button.disabled = true;
      try {
        const permission = await Notification.requestPermission();
        if (permission === "granted") {
          await showAlert("MediTrack notifications enabled", {
            body: "Keep this dashboard open to receive reminders at scheduled times."
          });
          startChecking();
          return;
        }
        alert("Notifications were not enabled. You can change this in your browser site settings.");
      } catch (_) {
        alert("This browser could not display an alert. Check your browser notification settings.");
      }
      button.disabled = false;
    });
  }
})();
