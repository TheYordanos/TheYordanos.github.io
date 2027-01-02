(function () {
	"use strict";

	var root = document.documentElement;
	var themeBtn = document.getElementById("theme-toggle");
	function themeLabel() {
		if (themeBtn) themeBtn.textContent = root.classList.contains("dark") ? "[light]" : "[dark]";
	}
	themeLabel();
	if (themeBtn) {
		themeBtn.addEventListener("click", function () {
			var dark = root.classList.toggle("dark");
			try { localStorage.setItem("ty_theme", dark ? "dark" : "light"); } catch (e) {}
			themeLabel();
		});
	}

	if (navigator.clipboard) {
		document.querySelectorAll("main pre").forEach(function (pre) {
			var btn = document.createElement("button");
			btn.type = "button";
			btn.className = "copy";
			btn.textContent = "Copy";
			btn.addEventListener("click", function () {
				var code = pre.querySelector("code") || pre;
				navigator.clipboard.writeText(code.textContent).then(function () {
					btn.textContent = "Copied";
					setTimeout(function () { btn.textContent = "Copy"; }, 1200);
				}, function () {});
			});
			var figure = pre.closest("figure.gist-file");
			var caption = figure && figure.querySelector("figcaption");
			if (caption) caption.appendChild(btn);
			else pre.insertBefore(btn, pre.firstChild);
		});
	}

	var input = document.getElementById("docs-search");
	var box = document.getElementById("docs-results");
	if (!input || !box) return;

	var project = input.dataset.project || "";
	var pages = null;
	var loading = false;

	function load() {
		if (loading) return;
		loading = true;
		fetch("search.json").then(function (r) { return r.json(); }).then(function (all) {
			pages = all.filter(function (e) { return e.j === project; }).map(function (e) {
				return {
					title: e.t, url: e.u, trail: e.p, desc: e.d || "",
					lt: e.t.toLowerCase(), ld: (e.d || "").toLowerCase(),
					sections: e.s.map(function (s) {
						return { name: s[0], id: s[1], text: s[2],
						         ln: s[0].toLowerCase(), lx: s[2].toLowerCase() };
					})
				};
			});
			run();
		}, function () { loading = false; });
	}

	function snippet(text, term) {
		var at = text.toLowerCase().indexOf(term);
		if (at < 0) return text.slice(0, 100);
		var from = Math.max(0, at - 40);
		return (from ? "\u2026" : "") + text.slice(from, at + 100) + "\u2026";
	}

	function el(tag, text, cls) {
		var node = document.createElement(tag);
		node.textContent = text;
		if (cls) node.className = cls;
		return node;
	}

	function run() {
		var q = input.value.trim().toLowerCase();
		box.textContent = "";
		if (!q) return;
		if (!pages) { load(); return; }

		var terms = q.split(/\s+/);
		var hits = [];
		pages.forEach(function (p) {
			var found = terms.every(function (t) {
				return p.lt.indexOf(t) >= 0 || p.ld.indexOf(t) >= 0 || p.sections.some(function (s) {
					return s.ln.indexOf(t) >= 0 || s.lx.indexOf(t) >= 0;
				});
			});
			if (!found) return;

			var score = 0, best = null, bestScore = 0;
			terms.forEach(function (t) {
				if (p.lt.indexOf(t) >= 0) score += 10;
				if (p.ld.indexOf(t) >= 0) score += 3;
			});
			p.sections.forEach(function (s) {
				var sc = 0;
				terms.forEach(function (t) {
					if (s.ln.indexOf(t) >= 0) sc += 5;
					if (s.lx.indexOf(t) >= 0) sc += 1;
				});
				score += sc;
				if (sc > bestScore) { bestScore = sc; best = s; }
			});
			hits.push({ page: p, score: score, section: best });
		});

		hits.sort(function (a, b) { return b.score - a.score; });
		if (!hits.length) { box.appendChild(el("p", "No results.", "none")); return; }

		hits.slice(0, 8).forEach(function (h) {
			var a = document.createElement("a");
			a.href = h.page.url + (h.section && h.section.id ? "#" + h.section.id : "");
			a.appendChild(el("strong", h.page.title));
			var where = [h.page.trail, h.section && h.section.name].filter(Boolean).join(" / ");
			if (where) a.appendChild(el("small", where));
			var text = h.section && h.section.text ? snippet(h.section.text, terms[0]) : h.page.desc;
			if (text) a.appendChild(el("small", text));
			box.appendChild(a);
		});
	}

	input.addEventListener("input", run);
	input.addEventListener("focus", load);
	input.addEventListener("keydown", function (e) {
		if (e.key === "Escape") { input.value = ""; run(); }
	});
})();

(function () {
	"use strict";

	var main = document.querySelector("main");
	if (!main || !window.ResizeObserver) return;
	var wide = window.matchMedia("(min-width: 72rem)");

	function stack() {
		var notes = main.querySelectorAll(".sidenote");
		notes.forEach(function (n) { n.style.marginTop = ""; });
		if (!wide.matches) return;
		var bottom = -Infinity;
		notes.forEach(function (n) {
			if (!n.getClientRects().length) return; // hidden
			var gap = bottom + 8 - n.getBoundingClientRect().top;
			if (gap > 0) n.style.marginTop = gap + "px";
			bottom = n.getBoundingClientRect().bottom;
		});
	}

	new ResizeObserver(stack).observe(main);
	wide.addEventListener("change", stack);
	window.addEventListener("load", stack);
})();

(function () {
	"use strict";

	var list = document.getElementById("games");
	var stage = document.getElementById("stage");
	if (!window.GAMES || (!list && !stage)) return;

	function el(tag, props) {
		return Object.assign(document.createElement(tag), props);
	}

	function linkLine(g) {
		var line = el("p", {});
		g.links.forEach(function (link, i) {
			if (i) line.append(" \u00b7 ");
			line.append(el("a", { href: link.url, textContent: link.label }));
		});
		return line;
	}

	if (list) {
		if (!GAMES.length) list.textContent = "No games yet.";
		GAMES.forEach(function (g) {
			var card = el("article", { className: "card" });
			var play = el("a", { href: "games/play.html?game=" + encodeURIComponent(g.id) });
			var img = el("img", { alt: "", loading: "lazy", decoding: "async" });
			img.addEventListener("error", function () {
				img.replaceWith(el("div", { className: "no-thumb" }));
			});
			img.src = "games/" + g.id + "/tn.webp";
			play.append(img, el("h3", { textContent: g.title }));
			card.append(play, el("p", { textContent: g.description || "" }));

			if (g.links && g.links.length) card.appendChild(linkLine(g));
			list.appendChild(card);
		});
		return;
	}

	var title = document.getElementById("title");
	var id = new URLSearchParams(location.search).get("game");
	var g = GAMES.find(function (x) { return x.id === id; });
	if (!g) {
		title.textContent = "Game not found";
		stage.hidden = true;
		document.getElementById("tools").hidden = true;
		return;
	}
	document.title = g.title + " \u00b7 Games";
	title.textContent = g.title;
	document.getElementById("controls").textContent = g.controls ? "Controls: " + g.controls : "";

	var ratio = g.ratio || "16 / 9";
	var size = ratio.split("/").map(Number);
	var maxWidth = "calc(68vh * " + size[0] / size[1] + " + 2px)";
	var frame = el("iframe", { title: g.title, allow: "fullscreen; autoplay; gamepad" });
	frame.style.aspectRatio = ratio;
	stage.style.maxWidth = maxWidth;
	stage.style.marginInline = "auto";
	stage.classList.add("loading");
	frame.addEventListener("load", function () {
		stage.classList.remove("loading");
		frame.focus();
	});
	frame.src = g.id + "/index.html";
	stage.appendChild(frame);
	var bar = document.querySelector(".topbar-tools");
	var first = bar.firstChild;
	(g.links || []).forEach(function (link) {
		bar.insertBefore(el("a", { href: link.url, textContent: link.label }), first);
	});

	var full = document.getElementById("fullscreen");
	full.hidden = !document.fullscreenEnabled;
	full.addEventListener("click", function () {
		stage.requestFullscreen().then(function () { frame.focus(); });
	});
	document.addEventListener("fullscreenchange", function () {
		stage.style.maxWidth = document.fullscreenElement ? "none" : maxWidth;
	});
})();
