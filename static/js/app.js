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
  if (button) {
    button.addEventListener("click", async function () {
      if (!("Notification" in window)) {
        alert("This browser does not support notifications. You can still use the dashboard reminders.");
        return;
      }
      const permission = await Notification.requestPermission();
      if (permission === "granted") {
        button.textContent = "Browser alerts enabled";
        button.disabled = true;
        new Notification("MediTrack notifications enabled", {
          body: "Keep this dashboard open to receive reminders at scheduled times."
        });
        localStorage.setItem("meditrack-notifications", "enabled");
      } else {
        alert("Notifications were not enabled. You can change this in your browser site settings.");
      }
    });
    if (localStorage.getItem("meditrack-notifications") === "enabled" && "Notification" in window && Notification.permission === "granted") {
      button.textContent = "Browser alerts enabled";
    }
  }

  // Browser notifications work only while the dashboard is open.
  const reminders = window.mediTrackReminders || [];
  if (reminders.length && "Notification" in window && Notification.permission === "granted") {
    const sentKey = "meditrack-sent-" + new Date().toISOString().slice(0, 10);
    let sent = {};
    try { sent = JSON.parse(sessionStorage.getItem(sentKey) || "{}"); } catch (_) {}
    function checkReminders() {
      const now = new Date();
      const hhmm = String(now.getHours()).padStart(2, "0") + ":" + String(now.getMinutes()).padStart(2, "0");
      reminders.forEach(function (item) {
        const key = item.name + "|" + item.time;
        if (item.time === hhmm && !sent[key]) {
          new Notification("Medicine reminder: " + item.name, {
            body: item.dosage + " · Scheduled for " + item.time,
            tag: key
          });
          sent[key] = true;
          sessionStorage.setItem(sentKey, JSON.stringify(sent));
        }
      });
    }
    checkReminders();
    window.setInterval(checkReminders, 15000);
  }
})();
