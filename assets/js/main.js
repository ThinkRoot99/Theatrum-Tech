/* Theatrum Tech: butonul zi/noapte și filtrele atlasului (căutare, categorie, țară, open source, găzduire proprie,
   ordine). Fără JavaScript, lista întreagă rămâne în pagină și fiecare categorie și țară are pagina ei. */
(function () {
  "use strict";
  var root = document.documentElement;

  var tema = document.querySelector(".tema");
  if (tema) tema.addEventListener("click", function () {
    var noapte = root.getAttribute("data-tema") === "noapte" ||
      (!root.getAttribute("data-tema") && matchMedia("(prefers-color-scheme: dark)").matches);
    var t = noapte ? "zi" : "noapte";
    root.setAttribute("data-tema", t);
    try { localStorage.setItem("theatrum-tema", t); } catch (e) {}
  });

  var lista = document.querySelector("#atlas .fise");
  if (!lista) return;
  var fise = Array.prototype.slice.call(lista.children);
  var q = document.getElementById("q"), cat = document.getElementById("f-cat"), tara = document.getElementById("f-tara"),
      os = document.getElementById("f-os"), sh = document.getElementById("f-sh"), ord = document.getElementById("f-ord"),
      gol = document.getElementById("f-gol"), rez = document.getElementById("rezultat"), nimic = document.getElementById("nimic");
  document.querySelector(".filtre").hidden = false;

  // ce vine în adresă (?q=…&cat=…&country=…&os=1&self=1&sort=…), ca o căutare să poată fi trimisă cuiva
  var p = new URLSearchParams(location.search);
  q.value = p.get("q") || "";
  cat.value = p.get("cat") || "";
  tara.value = (p.get("country") || "").toUpperCase();
  os.checked = p.get("os") === "1";
  sh.checked = p.get("self") === "1";
  ord.value = p.get("sort") || "nume";

  function aplica(scrieAdresa) {
    var cuvinte = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean), n = 0;
    fise.forEach(function (f) {
      var d = f.dataset, ok = (!cat.value || d.cat === cat.value) && (!tara.value || d.tara === tara.value) &&
        (!os.checked || d.os === "yes") && (!sh.checked || d.sh === "1") &&
        cuvinte.every(function (w) { return d.cauta.indexOf(w) !== -1; });
      f.hidden = !ok;
      if (ok) n++;
    });
    var sortat = fise.slice();
    if (ord.value === "nou") sortat.sort(function (a, b) { return b.dataset.adaugat.localeCompare(a.dataset.adaugat); });
    else if (ord.value === "vechi") sortat.sort(function (a, b) { return (+a.dataset.an || 9999) - (+b.dataset.an || 9999); });
    sortat.forEach(function (f) { lista.appendChild(f); });
    rez.textContent = n === fise.length ? n + " entries" : n + " of " + fise.length + " entries";
    nimic.hidden = n > 0;
    if (scrieAdresa) {
      var a = new URLSearchParams();
      if (q.value.trim()) a.set("q", q.value.trim());
      if (cat.value) a.set("cat", cat.value);
      if (tara.value) a.set("country", tara.value.toLowerCase());
      if (os.checked) a.set("os", "1");
      if (sh.checked) a.set("self", "1");
      if (ord.value !== "nume") a.set("sort", ord.value);
      var s = a.toString();
      history.replaceState(null, "", location.pathname + (s ? "?" + s : "") + location.hash);
    }
  }
  [q, cat, tara, os, sh, ord].forEach(function (el) {
    el.addEventListener(el === q ? "input" : "change", function () { aplica(true); });
  });
  gol.addEventListener("click", function () {
    q.value = ""; cat.value = ""; tara.value = ""; os.checked = false; sh.checked = false; ord.value = "nume";
    aplica(true);
  });
  document.querySelector(".cauta-mare").addEventListener("submit", function (ev) {
    ev.preventDefault();
    aplica(true);
    document.getElementById("atlas").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  });
  aplica(false);
  if (location.search && !location.hash) document.getElementById("atlas").scrollIntoView();
})();
