// Klucz parowania z kodu QR (od v0.9).
// Kod QR na stronie startowej prowadzi na adres z kluczem (?k=...). Zapamiętujemy go w telefonie i doklejamy
// do każdego zapytania do panelu. Bez klucza serwer odpowiada 401: wtedy pokazujemy, co zrobić.
(function () {
  "use strict";
  var NAZWA = "klucz_panelu";
  var adres = new URL(location.href);
  var klucz = adres.searchParams.get("k") || "";
  try {
    if (klucz) localStorage.setItem(NAZWA, klucz);
    else klucz = localStorage.getItem(NAZWA) || "";
  } catch (e) { /* tryb prywatny: klucz działa tylko do zamknięcia karty */ }
  // klucz zostaje w adresie: „Dodaj do ekranu głównego” zapamięta go razem z adresem (iPhone ma dla skrótu osobną pamięć)
  if (klucz && adres.searchParams.get("k") !== klucz) {
    adres.searchParams.set("k", klucz);
    history.replaceState(history.state, "", adres);
  }
  window.KLUCZ_PANELU = klucz;

  var zwyklyFetch = window.fetch.bind(window);
  var pokazany = false;
  window.fetch = function (cel, opcje) {
    opcje = Object.assign({}, opcje || {});
    if (klucz) opcje.headers = Object.assign({}, opcje.headers || {}, { "X-Panel-Klucz": klucz });
    return zwyklyFetch(cel, opcje).then(function (odp) {
      if (odp.status === 401 && !pokazany) { pokazany = true; brakKlucza(); }
      return odp;
    });
  };

  function brakKlucza() {
    var pl = (navigator.language || "").indexOf("pl") === 0 && adres.searchParams.get("lang") !== "en";
    var t = pl
      ? ["To urządzenie nie jest połączone z panelem",
         "Na komputerze otwórz stronę startową panelu (otwiera się sama po uruchomieniu TruckPanel.exe) i zeskanuj kod QR jeszcze raz.",
         "Od wersji 0.9 kod QR ma w sobie klucz: tylko Twoje telefony i tablety mogą sterować grą. Jeśli masz skrót na ekranie głównym, usuń go i dodaj na nowo po zeskanowaniu."]
      : ["This device is not paired with the panel",
         "On the PC open the panel start page (it opens by itself when you run TruckPanel.exe) and scan the QR code again.",
         "Since version 0.9 the QR code contains a key, so only your phones and tablets can control the game. If you have a home screen shortcut, remove it and add it again after scanning."];
    var el = document.createElement("div");
    el.setAttribute("style", "position:fixed;inset:0;z-index:99999;background:#121212;color:#ecebe8;display:flex;flex-direction:column;" +
      "align-items:center;justify-content:center;gap:14px;padding:24px;text-align:center;font:500 17px/1.45 'Barlow Semi Condensed','Segoe UI',sans-serif");
    el.innerHTML = '<div style="font-size:54px">🔑</div><div style="font:800 26px/1.15 \'Saira Condensed\',sans-serif;text-transform:uppercase;max-width:22ch"></div>' +
      '<div style="max-width:46ch"></div><div style="max-width:46ch;color:#9a9893;font-size:15px"></div>';
    el.children[1].textContent = t[0];
    el.children[2].textContent = t[1];
    el.children[3].textContent = t[2];
    document.documentElement.appendChild(el);  // poza <body>, bo body panelu ma zoom
  }
})();
