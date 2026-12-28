window.NOVA = window.NOVA || {};
// Données générées (icônes, domaines, QR code) : ne pas modifier à la main.
NOVA.ICONES = {"globe": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18\"/>", "leaf": "<path d=\"M5 20c0-9 6-15 15-15 0 9-6 15-15 15z\"/><path d=\"M5 20l8-8\"/>", "heart": "<path d=\"M12 20s-7.5-4.6-7.5-10.2A4.2 4.2 0 0 1 12 7.4a4.2 4.2 0 0 1 7.5 2.4C19.5 15.4 12 20 12 20z\"/>", "flask": "<path d=\"M9 3h6M10 3v6l-5.4 9.3A1.8 1.8 0 0 0 6.2 21h11.6a1.8 1.8 0 0 0 1.6-2.7L14 9V3\"/><path d=\"M7.4 15h9.2\"/>", "dna": "<path d=\"M7 3c0 6 10 6 10 9s-10 3-10 9M17 3c0 6-10 6-10 9s10 3 10 9\"/><path d=\"M8.5 6.5h7M8.5 17.5h7\"/>", "mountain": "<path d=\"M3 20l6.5-11 4 6.5 2.5-4L21 20z\"/>", "phone": "<rect x=\"7\" y=\"2.5\" width=\"10\" height=\"19\" rx=\"2.2\"/><path d=\"M11 18.3h2\"/>", "chip": "<rect x=\"6.5\" y=\"6.5\" width=\"11\" height=\"11\" rx=\"2\"/><path d=\"M9.5 2.5v4M14.5 2.5v4M9.5 17.5v4M14.5 17.5v4M2.5 9.5h4M2.5 14.5h4M17.5 9.5h4M17.5 14.5h4\"/>", "sparkles": "<path d=\"M11 3l1.9 5.1L18 10l-5.1 1.9L11 17l-1.9-5.1L4 10l5.1-1.9z\"/><path d=\"M18.5 14.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z\"/>", "car": "<path d=\"M4 16.5h16v-3.2l-2-5.3H6l-2 5.3z\"/><circle cx=\"7.5\" cy=\"17\" r=\"1.6\"/><circle cx=\"16.5\" cy=\"17\" r=\"1.6\"/><path d=\"M4.5 12.5h15\"/>", "rocket": "<path d=\"M12 2.5c3.3 2.2 5 6 5 10l-2 3.5H9l-2-3.5c0-4 1.7-7.8 5-10z\"/><circle cx=\"12\" cy=\"9.5\" r=\"1.7\"/><path d=\"M9.5 16l-1.5 4.5M14.5 16l1.5 4.5M12 16v5\"/>", "bolt": "<path d=\"M13.5 2.5L4.5 14h7l-1 7.5 9-11.5h-7z\"/>", "gamepad": "<rect x=\"2.5\" y=\"7\" width=\"19\" height=\"10.5\" rx=\"5.2\"/><path d=\"M7 12.2h4M9 10.2v4\"/><circle cx=\"15.5\" cy=\"11\" r=\".9\"/><circle cx=\"17.5\" cy=\"13.4\" r=\".9\"/>", "factory": "<path d=\"M3 21V10.5l5 3v-3l5 3V6.5l8 4V21z\"/><path d=\"M7 17h2M12 17h2M17 17h2\"/>", "search": "<circle cx=\"11\" cy=\"11\" r=\"6.5\"/><path d=\"M16 16l4.5 4.5\"/>", "arrow": "<path d=\"M5 12h14M13 6l6 6-6 6\"/>", "calendar": "<rect x=\"3.5\" y=\"5\" width=\"17\" height=\"15.5\" rx=\"2.5\"/><path d=\"M3.5 10h17M8 3v4M16 3v4\"/>", "share": "<circle cx=\"18\" cy=\"5.5\" r=\"2.5\"/><circle cx=\"6\" cy=\"12\" r=\"2.5\"/><circle cx=\"18\" cy=\"18.5\" r=\"2.5\"/><path d=\"M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1\"/>", "bookmark": "<path d=\"M6.5 3.5h11v17l-5.5-4-5.5 4z\"/>", "external": "<path d=\"M14 4h6v6M20 4l-9 9\"/><path d=\"M18 14v5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 19V7.5A1.5 1.5 0 0 1 5.5 6H10\"/>", "menu": "<path d=\"M4 7h16M4 12h16M4 17h16\"/>", "chevron": "<path d=\"M9 6l6 6-6 6\"/>", "chevdown": "<path d=\"M6 9l6 6 6-6\"/>", "bell": "<path d=\"M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15z\"/><path d=\"M10 20.5a2 2 0 0 0 4 0\"/>", "check": "<path d=\"M5 12.5l4.5 4.5L19 7.5\"/>", "link": "<path d=\"M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1\"/><path d=\"M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1\"/>", "pin": "<path d=\"M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z\"/><circle cx=\"12\" cy=\"10\" r=\"2.3\"/>", "clock": "<circle cx=\"12\" cy=\"12\" r=\"8.5\"/><path d=\"M12 7.5V12l3 2\"/>", "filter": "<path d=\"M4 6h16M7 12h10M10 18h4\"/>", "sun": "<circle cx=\"12\" cy=\"12\" r=\"4\"/><path d=\"M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8\"/>", "moon": "<path d=\"M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z\"/>", "info": "<circle cx=\"12\" cy=\"12\" r=\"8.5\"/><path d=\"M12 11v5.5M12 7.8v.1\"/>", "close": "<path d=\"M6 6l12 12M18 6L6 18\"/>", "thumbup": "<path d=\"M7.5 10.5v9.5h-3v-9.5zM7.5 10.5l3.6-6.8a1.8 1.8 0 0 1 3.3 1.3l-.9 4h5a2 2 0 0 1 2 2.3l-1.2 6.4a2.3 2.3 0 0 1-2.3 1.8H7.5\"/>", "thumbdown": "<path d=\"M7.5 13.5V4h-3v9.5zM7.5 13.5l3.6 6.8a1.8 1.8 0 0 0 3.3-1.3l-.9-4h5a2 2 0 0 0 2-2.3l-1.2-6.4A2.3 2.3 0 0 0 17 4.5H7.5\"/>", "list": "<path d=\"M9 6h11M9 12h11M9 18h11\"/><circle cx=\"4.5\" cy=\"6\" r=\".9\"/><circle cx=\"4.5\" cy=\"12\" r=\".9\"/><circle cx=\"4.5\" cy=\"18\" r=\".9\"/>", "grid": "<rect x=\"4\" y=\"4\" width=\"7\" height=\"7\" rx=\"1.5\"/><rect x=\"13\" y=\"4\" width=\"7\" height=\"7\" rx=\"1.5\"/><rect x=\"4\" y=\"13\" width=\"7\" height=\"7\" rx=\"1.5\"/><rect x=\"13\" y=\"13\" width=\"7\" height=\"7\" rx=\"1.5\"/>", "eye": "<path d=\"M2.5 12s3.5-6.5 9.5-6.5 9.5 6.5 9.5 6.5-3.5 6.5-9.5 6.5S2.5 12 2.5 12z\"/><circle cx=\"12\" cy=\"12\" r=\"2.8\"/>", "shield": "<path d=\"M12 3l7.5 3v5.5c0 4.8-3.2 8.2-7.5 9.5-4.3-1.3-7.5-4.7-7.5-9.5V6z\"/><path d=\"M8.8 12l2.2 2.2 4.2-4.4\"/>", "robot": "<rect x=\"5\" y=\"8\" width=\"14\" height=\"11\" rx=\"3\"/><path d=\"M12 4.5V8M9.5 13h.01M14.5 13h.01M9.5 16.5h5\"/>", "doc": "<path d=\"M7 3h7l5 5v13H7z\"/><path d=\"M14 3v5h5M10 13h6M10 17h6\"/>", "users": "<circle cx=\"9\" cy=\"9\" r=\"3.2\"/><path d=\"M3.5 19.5c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5\"/><circle cx=\"17\" cy=\"9.5\" r=\"2.4\"/><path d=\"M16 14.6c2.4.1 4 1.7 4.5 4.4\"/>", "star": "<path d=\"M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.8 6.8 19.6l1-5.8-4.3-4.1 5.9-.8z\"/>"};
NOVA.FAM = {"space": {"nom": "Espace", "tuile": "#5B4CF0", "fg": "#fff", "encre": "#4A3BD6", "ico": "globe"}, "environment": {"nom": "Environnement & climat", "tuile": "#12A37F", "fg": "#fff", "encre": "#0B7D61", "ico": "leaf"}, "health": {"nom": "Santé & médecine", "tuile": "#F0466B", "fg": "#fff", "encre": "#C8264B", "ico": "heart"}, "physics": {"nom": "Physique & chimie", "tuile": "#FF7A1A", "fg": "#2A1300", "encre": "#B85000", "ico": "flask"}, "life": {"nom": "Vivant", "tuile": "#F2C230", "fg": "#2B2000", "encre": "#8A6A00", "ico": "dna"}, "earth": {"nom": "Terre & histoire", "tuile": "#B5653A", "fg": "#fff", "encre": "#8E4E2B", "ico": "mountain"}, "mobile": {"nom": "Appareils & objets", "tuile": "#5B4CF0", "fg": "#fff", "encre": "#4A3BD6", "ico": "phone"}, "computing": {"nom": "Informatique & puces", "tuile": "#1E8FE0", "fg": "#fff", "encre": "#0F6FB3", "ico": "chip"}, "ai_software": {"nom": "IA & logiciels", "tuile": "#F0466B", "fg": "#fff", "encre": "#C8264B", "ico": "sparkles"}, "mobility": {"nom": "Transports", "tuile": "#FF7A1A", "fg": "#2A1300", "encre": "#B85000", "ico": "car"}, "aerospace": {"nom": "Espace, aviation & défense", "tuile": "#12A37F", "fg": "#fff", "encre": "#0B7D61", "ico": "rocket"}, "energy_home": {"nom": "Énergie & maison", "tuile": "#F2C230", "fg": "#2B2000", "encre": "#8A6A00", "ico": "bolt"}, "gaming": {"nom": "Jeux vidéo & consoles", "tuile": "#C24CF0", "fg": "#fff", "encre": "#9A2BC4", "ico": "gamepad"}, "tech_other": {"nom": "Industrie & fabrication", "tuile": "#9B3D8F", "fg": "#fff", "encre": "#8A3480", "ico": "factory"}};
// QR codes : ouvrent directement la fiche Google Play (utm_medium=qr), un pour le site, un pour les visiteurs de Product Hunt
NOVA.QR = { n: 37, p: "M0 0h7v1h-7zM9 0h3v1h-3zM16 0h1v1h-1zM19 0h2v1h-2zM23 0h1v1h-1zM26 0h1v1h-1zM28 0h1v1h-1zM30 0h7v1h-7zM0 1h1v1h-1zM6 1h1v1h-1zM8 1h1v1h-1zM14 1h2v1h-2zM17 1h2v1h-2zM20 1h1v1h-1zM22 1h1v1h-1zM24 1h1v1h-1zM27 1h1v1h-1zM30 1h1v1h-1zM36 1h1v1h-1zM0 2h1v1h-1zM2 2h3v1h-3zM6 2h1v1h-1zM9 2h1v1h-1zM12 2h1v1h-1zM14 2h3v1h-3zM18 2h1v1h-1zM20 2h4v1h-4zM27 2h1v1h-1zM30 2h1v1h-1zM32 2h3v1h-3zM36 2h1v1h-1zM0 3h1v1h-1zM2 3h3v1h-3zM6 3h1v1h-1zM8 3h2v1h-2zM13 3h1v1h-1zM15 3h4v1h-4zM22 3h7v1h-7zM30 3h1v1h-1zM32 3h3v1h-3zM36 3h1v1h-1zM0 4h1v1h-1zM2 4h3v1h-3zM6 4h1v1h-1zM9 4h1v1h-1zM11 4h1v1h-1zM16 4h2v1h-2zM19 4h5v1h-5zM26 4h1v1h-1zM28 4h1v1h-1zM30 4h1v1h-1zM32 4h3v1h-3zM36 4h1v1h-1zM0 5h1v1h-1zM6 5h1v1h-1zM8 5h2v1h-2zM12 5h1v1h-1zM14 5h3v1h-3zM22 5h1v1h-1zM24 5h2v1h-2zM27 5h2v1h-2zM30 5h1v1h-1zM36 5h1v1h-1zM0 6h7v1h-7zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM18 6h1v1h-1zM20 6h1v1h-1zM22 6h1v1h-1zM24 6h1v1h-1zM26 6h1v1h-1zM28 6h1v1h-1zM30 6h7v1h-7zM9 7h1v1h-1zM14 7h2v1h-2zM19 7h1v1h-1zM21 7h1v1h-1zM23 7h1v1h-1zM26 7h2v1h-2zM0 8h5v1h-5zM6 8h4v1h-4zM12 8h2v1h-2zM17 8h1v1h-1zM20 8h1v1h-1zM22 8h4v1h-4zM27 8h1v1h-1zM29 8h1v1h-1zM31 8h1v1h-1zM33 8h1v1h-1zM35 8h1v1h-1zM1 9h3v1h-3zM7 9h1v1h-1zM9 9h1v1h-1zM14 9h1v1h-1zM16 9h1v1h-1zM19 9h7v1h-7zM28 9h1v1h-1zM31 9h1v1h-1zM33 9h3v1h-3zM3 10h1v1h-1zM5 10h2v1h-2zM8 10h1v1h-1zM13 10h1v1h-1zM15 10h2v1h-2zM21 10h2v1h-2zM24 10h7v1h-7zM33 10h2v1h-2zM36 10h1v1h-1zM0 11h2v1h-2zM3 11h1v1h-1zM5 11h1v1h-1zM8 11h2v1h-2zM11 11h2v1h-2zM19 11h1v1h-1zM21 11h4v1h-4zM26 11h1v1h-1zM28 11h6v1h-6zM35 11h1v1h-1zM1 12h2v1h-2zM4 12h1v1h-1zM6 12h1v1h-1zM9 12h1v1h-1zM13 12h1v1h-1zM15 12h3v1h-3zM20 12h1v1h-1zM22 12h1v1h-1zM25 12h2v1h-2zM30 12h1v1h-1zM32 12h3v1h-3zM36 12h1v1h-1zM0 13h1v1h-1zM3 13h1v1h-1zM9 13h4v1h-4zM14 13h1v1h-1zM16 13h1v1h-1zM19 13h2v1h-2zM23 13h1v1h-1zM31 13h1v1h-1zM34 13h2v1h-2zM0 14h1v1h-1zM3 14h1v1h-1zM5 14h2v1h-2zM8 14h3v1h-3zM13 14h3v1h-3zM20 14h3v1h-3zM24 14h1v1h-1zM26 14h4v1h-4zM31 14h2v1h-2zM34 14h3v1h-3zM2 15h2v1h-2zM5 15h1v1h-1zM9 15h1v1h-1zM15 15h2v1h-2zM18 15h1v1h-1zM20 15h4v1h-4zM27 15h2v1h-2zM31 15h1v1h-1zM33 15h1v1h-1zM36 15h1v1h-1zM1 16h2v1h-2zM4 16h1v1h-1zM6 16h2v1h-2zM12 16h4v1h-4zM17 16h1v1h-1zM24 16h4v1h-4zM29 16h2v1h-2zM32 16h3v1h-3zM36 16h1v1h-1zM0 17h2v1h-2zM3 17h2v1h-2zM8 17h1v1h-1zM10 17h3v1h-3zM14 17h7v1h-7zM23 17h1v1h-1zM28 17h1v1h-1zM31 17h1v1h-1zM34 17h2v1h-2zM0 18h3v1h-3zM4 18h1v1h-1zM6 18h2v1h-2zM10 18h1v1h-1zM14 18h3v1h-3zM22 18h1v1h-1zM26 18h2v1h-2zM30 18h3v1h-3zM34 18h3v1h-3zM1 19h1v1h-1zM3 19h1v1h-1zM5 19h1v1h-1zM9 19h2v1h-2zM14 19h1v1h-1zM19 19h3v1h-3zM26 19h1v1h-1zM29 19h1v1h-1zM31 19h2v1h-2zM36 19h1v1h-1zM0 20h4v1h-4zM5 20h2v1h-2zM10 20h7v1h-7zM22 20h2v1h-2zM25 20h6v1h-6zM32 20h1v1h-1zM34 20h3v1h-3zM0 21h2v1h-2zM4 21h2v1h-2zM8 21h4v1h-4zM14 21h1v1h-1zM17 21h1v1h-1zM19 21h2v1h-2zM23 21h2v1h-2zM26 21h1v1h-1zM28 21h1v1h-1zM31 21h1v1h-1zM33 21h1v1h-1zM35 21h1v1h-1zM0 22h1v1h-1zM2 22h1v1h-1zM4 22h5v1h-5zM14 22h4v1h-4zM20 22h1v1h-1zM22 22h1v1h-1zM24 22h1v1h-1zM26 22h4v1h-4zM31 22h3v1h-3zM35 22h2v1h-2zM2 23h1v1h-1zM4 23h2v1h-2zM7 23h1v1h-1zM9 23h1v1h-1zM15 23h2v1h-2zM20 23h2v1h-2zM28 23h2v1h-2zM31 23h2v1h-2zM36 23h1v1h-1zM1 24h4v1h-4zM6 24h1v1h-1zM8 24h3v1h-3zM13 24h3v1h-3zM17 24h1v1h-1zM22 24h1v1h-1zM24 24h3v1h-3zM29 24h2v1h-2zM32 24h5v1h-5zM0 25h4v1h-4zM10 25h2v1h-2zM13 25h1v1h-1zM19 25h2v1h-2zM23 25h1v1h-1zM28 25h1v1h-1zM31 25h1v1h-1zM34 25h2v1h-2zM0 26h1v1h-1zM2 26h1v1h-1zM6 26h1v1h-1zM8 26h3v1h-3zM14 26h5v1h-5zM22 26h1v1h-1zM27 26h1v1h-1zM29 26h1v1h-1zM31 26h3v1h-3zM35 26h2v1h-2zM0 27h1v1h-1zM2 27h2v1h-2zM8 27h3v1h-3zM12 27h1v1h-1zM14 27h3v1h-3zM19 27h1v1h-1zM21 27h2v1h-2zM24 27h1v1h-1zM26 27h6v1h-6zM36 27h1v1h-1zM0 28h1v1h-1zM6 28h1v1h-1zM9 28h1v1h-1zM11 28h2v1h-2zM14 28h2v1h-2zM17 28h1v1h-1zM20 28h1v1h-1zM22 28h13v1h-13zM8 29h2v1h-2zM11 29h1v1h-1zM13 29h2v1h-2zM16 29h8v1h-8zM25 29h1v1h-1zM28 29h1v1h-1zM32 29h2v1h-2zM0 30h7v1h-7zM8 30h2v1h-2zM12 30h6v1h-6zM22 30h1v1h-1zM28 30h1v1h-1zM30 30h1v1h-1zM32 30h1v1h-1zM35 30h2v1h-2zM0 31h1v1h-1zM6 31h1v1h-1zM9 31h2v1h-2zM14 31h1v1h-1zM19 31h3v1h-3zM23 31h1v1h-1zM26 31h1v1h-1zM28 31h1v1h-1zM32 31h1v1h-1zM35 31h2v1h-2zM0 32h1v1h-1zM2 32h3v1h-3zM6 32h1v1h-1zM8 32h1v1h-1zM12 32h4v1h-4zM17 32h1v1h-1zM22 32h2v1h-2zM25 32h8v1h-8zM34 32h1v1h-1zM0 33h1v1h-1zM2 33h3v1h-3zM6 33h1v1h-1zM8 33h1v1h-1zM11 33h1v1h-1zM13 33h1v1h-1zM16 33h1v1h-1zM19 33h1v1h-1zM21 33h5v1h-5zM28 33h1v1h-1zM30 33h1v1h-1zM32 33h3v1h-3zM0 34h1v1h-1zM2 34h3v1h-3zM6 34h1v1h-1zM8 34h1v1h-1zM14 34h2v1h-2zM20 34h3v1h-3zM26 34h2v1h-2zM31 34h1v1h-1zM35 34h2v1h-2zM0 35h1v1h-1zM6 35h1v1h-1zM8 35h1v1h-1zM14 35h1v1h-1zM20 35h5v1h-5zM28 35h2v1h-2zM32 35h2v1h-2zM36 35h1v1h-1zM0 36h7v1h-7zM8 36h3v1h-3zM12 36h6v1h-6zM19 36h1v1h-1zM22 36h1v1h-1zM25 36h2v1h-2zM29 36h1v1h-1zM31 36h6v1h-6z" };
NOVA.QR_PH = { n: 41, p: "M0 0h7v1h-7zM8 0h1v1h-1zM10 0h3v1h-3zM15 0h4v1h-4zM20 0h1v1h-1zM23 0h1v1h-1zM25 0h6v1h-6zM34 0h7v1h-7zM0 1h1v1h-1zM6 1h1v1h-1zM8 1h1v1h-1zM11 1h2v1h-2zM17 1h1v1h-1zM19 1h2v1h-2zM22 1h1v1h-1zM24 1h1v1h-1zM26 1h1v1h-1zM29 1h1v1h-1zM31 1h2v1h-2zM34 1h1v1h-1zM40 1h1v1h-1zM0 2h1v1h-1zM2 2h3v1h-3zM6 2h1v1h-1zM8 2h2v1h-2zM11 2h1v1h-1zM13 2h1v1h-1zM19 2h1v1h-1zM21 2h1v1h-1zM23 2h2v1h-2zM28 2h3v1h-3zM32 2h1v1h-1zM34 2h1v1h-1zM36 2h3v1h-3zM40 2h1v1h-1zM0 3h1v1h-1zM2 3h3v1h-3zM6 3h1v1h-1zM8 3h2v1h-2zM11 3h2v1h-2zM14 3h2v1h-2zM17 3h2v1h-2zM20 3h1v1h-1zM23 3h3v1h-3zM27 3h1v1h-1zM30 3h2v1h-2zM34 3h1v1h-1zM36 3h3v1h-3zM40 3h1v1h-1zM0 4h1v1h-1zM2 4h3v1h-3zM6 4h1v1h-1zM9 4h2v1h-2zM12 4h3v1h-3zM17 4h4v1h-4zM23 4h1v1h-1zM25 4h1v1h-1zM27 4h1v1h-1zM30 4h1v1h-1zM34 4h1v1h-1zM36 4h3v1h-3zM40 4h1v1h-1zM0 5h1v1h-1zM6 5h1v1h-1zM8 5h2v1h-2zM11 5h3v1h-3zM16 5h2v1h-2zM19 5h1v1h-1zM25 5h1v1h-1zM28 5h1v1h-1zM31 5h2v1h-2zM34 5h1v1h-1zM40 5h1v1h-1zM0 6h7v1h-7zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM18 6h1v1h-1zM20 6h1v1h-1zM22 6h1v1h-1zM24 6h1v1h-1zM26 6h1v1h-1zM28 6h1v1h-1zM30 6h1v1h-1zM32 6h1v1h-1zM34 6h7v1h-7zM9 7h4v1h-4zM14 7h4v1h-4zM21 7h1v1h-1zM23 7h1v1h-1zM26 7h2v1h-2zM29 7h3v1h-3zM0 8h2v1h-2zM4 8h3v1h-3zM10 8h3v1h-3zM16 8h2v1h-2zM19 8h1v1h-1zM21 8h3v1h-3zM26 8h1v1h-1zM28 8h5v1h-5zM35 8h1v1h-1zM37 8h4v1h-4zM0 9h2v1h-2zM4 9h1v1h-1zM12 9h5v1h-5zM18 9h1v1h-1zM21 9h1v1h-1zM23 9h1v1h-1zM25 9h4v1h-4zM30 9h1v1h-1zM34 9h3v1h-3zM38 9h3v1h-3zM0 10h7v1h-7zM8 10h3v1h-3zM12 10h1v1h-1zM15 10h1v1h-1zM17 10h1v1h-1zM21 10h1v1h-1zM23 10h5v1h-5zM29 10h2v1h-2zM32 10h4v1h-4zM40 10h1v1h-1zM2 11h3v1h-3zM7 11h1v1h-1zM12 11h1v1h-1zM14 11h1v1h-1zM17 11h5v1h-5zM23 11h2v1h-2zM29 11h1v1h-1zM31 11h3v1h-3zM36 11h2v1h-2zM40 11h1v1h-1zM1 12h3v1h-3zM6 12h3v1h-3zM10 12h1v1h-1zM12 12h4v1h-4zM18 12h4v1h-4zM24 12h1v1h-1zM27 12h1v1h-1zM29 12h1v1h-1zM31 12h1v1h-1zM33 12h1v1h-1zM35 12h1v1h-1zM39 12h2v1h-2zM0 13h1v1h-1zM4 13h1v1h-1zM7 13h4v1h-4zM16 13h2v1h-2zM19 13h1v1h-1zM21 13h1v1h-1zM23 13h1v1h-1zM27 13h1v1h-1zM29 13h1v1h-1zM34 13h3v1h-3zM38 13h3v1h-3zM0 14h1v1h-1zM4 14h1v1h-1zM6 14h3v1h-3zM10 14h1v1h-1zM14 14h1v1h-1zM16 14h1v1h-1zM18 14h2v1h-2zM21 14h3v1h-3zM25 14h4v1h-4zM30 14h1v1h-1zM33 14h2v1h-2zM37 14h1v1h-1zM40 14h1v1h-1zM0 15h2v1h-2zM3 15h1v1h-1zM7 15h1v1h-1zM9 15h1v1h-1zM12 15h1v1h-1zM14 15h1v1h-1zM17 15h1v1h-1zM19 15h3v1h-3zM23 15h2v1h-2zM26 15h2v1h-2zM29 15h1v1h-1zM34 15h1v1h-1zM37 15h1v1h-1zM39 15h2v1h-2zM0 16h1v1h-1zM2 16h5v1h-5zM10 16h2v1h-2zM14 16h2v1h-2zM17 16h1v1h-1zM20 16h3v1h-3zM24 16h1v1h-1zM29 16h1v1h-1zM31 16h3v1h-3zM39 16h1v1h-1zM2 17h1v1h-1zM4 17h1v1h-1zM7 17h2v1h-2zM10 17h2v1h-2zM14 17h5v1h-5zM23 17h1v1h-1zM25 17h4v1h-4zM30 17h1v1h-1zM33 17h8v1h-8zM0 18h1v1h-1zM3 18h4v1h-4zM8 18h2v1h-2zM11 18h1v1h-1zM13 18h4v1h-4zM18 18h1v1h-1zM20 18h2v1h-2zM23 18h1v1h-1zM26 18h5v1h-5zM32 18h4v1h-4zM39 18h2v1h-2zM1 19h2v1h-2zM4 19h1v1h-1zM7 19h1v1h-1zM13 19h1v1h-1zM20 19h2v1h-2zM23 19h2v1h-2zM26 19h2v1h-2zM29 19h4v1h-4zM35 19h1v1h-1zM37 19h1v1h-1zM39 19h1v1h-1zM3 20h6v1h-6zM13 20h1v1h-1zM15 20h2v1h-2zM20 20h2v1h-2zM24 20h1v1h-1zM28 20h2v1h-2zM33 20h1v1h-1zM35 20h1v1h-1zM1 21h1v1h-1zM3 21h2v1h-2zM9 21h1v1h-1zM12 21h3v1h-3zM17 21h7v1h-7zM25 21h1v1h-1zM27 21h2v1h-2zM30 21h1v1h-1zM34 21h3v1h-3zM38 21h3v1h-3zM0 22h1v1h-1zM3 22h1v1h-1zM6 22h2v1h-2zM10 22h6v1h-6zM18 22h1v1h-1zM21 22h1v1h-1zM23 22h2v1h-2zM27 22h2v1h-2zM33 22h1v1h-1zM36 22h1v1h-1zM40 22h1v1h-1zM1 23h1v1h-1zM3 23h1v1h-1zM5 23h1v1h-1zM7 23h1v1h-1zM9 23h1v1h-1zM11 23h1v1h-1zM15 23h4v1h-4zM21 23h4v1h-4zM26 23h1v1h-1zM29 23h2v1h-2zM32 23h1v1h-1zM34 23h1v1h-1zM36 23h2v1h-2zM39 23h2v1h-2zM1 24h1v1h-1zM4 24h1v1h-1zM6 24h1v1h-1zM10 24h1v1h-1zM17 24h1v1h-1zM19 24h1v1h-1zM21 24h2v1h-2zM24 24h1v1h-1zM27 24h3v1h-3zM31 24h2v1h-2zM35 24h1v1h-1zM37 24h1v1h-1zM40 24h1v1h-1zM0 25h3v1h-3zM4 25h2v1h-2zM7 25h1v1h-1zM9 25h1v1h-1zM11 25h1v1h-1zM13 25h1v1h-1zM15 25h2v1h-2zM20 25h1v1h-1zM22 25h2v1h-2zM25 25h1v1h-1zM27 25h2v1h-2zM30 25h1v1h-1zM34 25h7v1h-7zM0 26h1v1h-1zM2 26h1v1h-1zM5 26h2v1h-2zM11 26h2v1h-2zM15 26h3v1h-3zM22 26h3v1h-3zM26 26h2v1h-2zM32 26h1v1h-1zM34 26h1v1h-1zM36 26h3v1h-3zM40 26h1v1h-1zM0 27h2v1h-2zM3 27h1v1h-1zM5 27h1v1h-1zM8 27h1v1h-1zM11 27h2v1h-2zM14 27h1v1h-1zM17 27h2v1h-2zM20 27h2v1h-2zM24 27h1v1h-1zM28 27h5v1h-5zM34 27h1v1h-1zM36 27h1v1h-1zM40 27h1v1h-1zM1 28h1v1h-1zM3 28h4v1h-4zM8 28h1v1h-1zM10 28h1v1h-1zM12 28h4v1h-4zM18 28h3v1h-3zM22 28h3v1h-3zM29 28h1v1h-1zM32 28h1v1h-1zM39 28h1v1h-1zM0 29h2v1h-2zM5 29h1v1h-1zM7 29h1v1h-1zM10 29h1v1h-1zM13 29h1v1h-1zM16 29h1v1h-1zM19 29h2v1h-2zM23 29h1v1h-1zM25 29h5v1h-5zM31 29h1v1h-1zM34 29h3v1h-3zM40 29h1v1h-1zM5 30h2v1h-2zM8 30h1v1h-1zM10 30h1v1h-1zM13 30h1v1h-1zM16 30h1v1h-1zM18 30h1v1h-1zM22 30h3v1h-3zM27 30h1v1h-1zM30 30h1v1h-1zM32 30h1v1h-1zM36 30h2v1h-2zM40 30h1v1h-1zM2 31h1v1h-1zM4 31h2v1h-2zM10 31h1v1h-1zM12 31h1v1h-1zM17 31h1v1h-1zM19 31h1v1h-1zM21 31h1v1h-1zM23 31h2v1h-2zM27 31h1v1h-1zM29 31h3v1h-3zM33 31h1v1h-1zM35 31h1v1h-1zM37 31h1v1h-1zM39 31h2v1h-2zM0 32h2v1h-2zM3 32h1v1h-1zM5 32h3v1h-3zM11 32h2v1h-2zM15 32h1v1h-1zM17 32h1v1h-1zM19 32h3v1h-3zM23 32h2v1h-2zM28 32h2v1h-2zM31 32h6v1h-6zM38 32h1v1h-1zM8 33h4v1h-4zM14 33h2v1h-2zM17 33h1v1h-1zM22 33h3v1h-3zM27 33h2v1h-2zM30 33h3v1h-3zM36 33h2v1h-2zM40 33h1v1h-1zM0 34h7v1h-7zM9 34h1v1h-1zM11 34h1v1h-1zM13 34h3v1h-3zM18 34h1v1h-1zM20 34h2v1h-2zM23 34h2v1h-2zM26 34h2v1h-2zM29 34h4v1h-4zM34 34h1v1h-1zM36 34h1v1h-1zM38 34h1v1h-1zM40 34h1v1h-1zM0 35h1v1h-1zM6 35h1v1h-1zM8 35h1v1h-1zM10 35h1v1h-1zM12 35h2v1h-2zM15 35h1v1h-1zM21 35h2v1h-2zM26 35h1v1h-1zM29 35h1v1h-1zM31 35h2v1h-2zM36 35h1v1h-1zM39 35h1v1h-1zM0 36h1v1h-1zM2 36h3v1h-3zM6 36h1v1h-1zM8 36h1v1h-1zM10 36h1v1h-1zM13 36h1v1h-1zM15 36h2v1h-2zM21 36h2v1h-2zM24 36h2v1h-2zM27 36h3v1h-3zM31 36h7v1h-7zM0 37h1v1h-1zM2 37h3v1h-3zM6 37h1v1h-1zM9 37h2v1h-2zM12 37h3v1h-3zM18 37h1v1h-1zM21 37h3v1h-3zM25 37h1v1h-1zM27 37h4v1h-4zM33 37h1v1h-1zM39 37h2v1h-2zM0 38h1v1h-1zM2 38h3v1h-3zM6 38h1v1h-1zM9 38h1v1h-1zM11 38h2v1h-2zM14 38h2v1h-2zM17 38h2v1h-2zM20 38h1v1h-1zM23 38h2v1h-2zM27 38h5v1h-5zM33 38h1v1h-1zM35 38h1v1h-1zM37 38h2v1h-2zM40 38h1v1h-1zM0 39h1v1h-1zM6 39h1v1h-1zM8 39h2v1h-2zM11 39h1v1h-1zM14 39h5v1h-5zM21 39h1v1h-1zM24 39h1v1h-1zM27 39h6v1h-6zM34 39h1v1h-1zM36 39h2v1h-2zM39 39h2v1h-2zM0 40h7v1h-7zM8 40h1v1h-1zM10 40h1v1h-1zM12 40h1v1h-1zM17 40h1v1h-1zM19 40h5v1h-5zM27 40h1v1h-1zM29 40h5v1h-5zM35 40h1v1h-1zM39 40h1v1h-1z" };
/* NovaSTEM, site web (11/12/2026) : briques communes à toutes les pages.
   Lecture seule de la base Supabase avec la clé PUBLIQUE (injectée à la compilation). */
"use strict";
window.NOVA = window.NOVA || {};
(function (N) {
  const m = document.querySelector('meta[name="nova-conf"]');
  const CONF = window.NOVA_CONF = m ? { url: m.dataset.url, cle: m.dataset.cle } : {};
  N.configOk = CONF.url && CONF.url.indexOf("__") !== 0;

  // ------------------------------------------------------------------ langue (28/12/2026)
  // Le site existe en français (à la racine) et en anglais (dossier en/, même code, textes en double ici).
  // La page de l'appli (app.html) est unique : elle choisit sa langue avec ?l= ou celle du navigateur.
  const Q = new URLSearchParams(location.search);
  const dansEn = document.documentElement.lang === "en";
  const pageAppli = /\/app\.html$/.test(location.pathname);
  const EN = N.EN = dansEn || (pageAppli && (Q.get("l") === "en" || (Q.get("l") !== "fr" && !/^fr/i.test(navigator.language || ""))));
  const L = N.L = (fr, en) => (EN ? en : fr);
  const LOC = N.LOC = EN ? "en-GB" : "fr-FR";
  const RACINE = dansEn ? "../" : "";                                   // pages communes aux deux langues
  N.page = (u) => (EN && !dansEn ? "en/" : "") + u;                     // page du site dans la langue en cours
  // Visiteur venu de Product Hunt (?ref=producthunt, ajouté par leur site) : l'origine est gardée le temps de la visite,
  // pour l'accueillir avec le bouton Google Play et compter ses installations dans la Play Console.
  N.ORIGINE = (() => {
    const vu = /producthunt/i.test(Q.get("ref") || Q.get("s") || Q.get("utm_source") || "") || /^https:\/\/([a-z]+\.)?producthunt\.com\//i.test(document.referrer);
    try { if (vu) sessionStorage.setItem("nova_origine", "producthunt"); return sessionStorage.getItem("nova_origine") || ""; } catch (e) { return vu ? "producthunt" : ""; }
  })();
  const UA = navigator.userAgent || "";
  N.ANDROID = /Android/i.test(UA);
  N.IOS = /iPhone|iPad|iPod/i.test(UA) || (/Macintosh/i.test(UA) && navigator.maxTouchPoints > 1);
  N.appli = (s) => `${RACINE}app.html?s=${N.ORIGINE || s}${EN ? "&l=en" : ""}`;
  // Lien Google Play avec l'origine (lue par la Play Console, aucune donnée personnelle). Sur Android, ouvre directement l'appli Google Play.
  N.lienPlay = (reseau, video, web) => {
    const type = ["site", "fiche", "domaine", "agenda"].includes(reseau) ? "site" : reseau === "producthunt" ? "lancement" : "video";
    const ref = encodeURIComponent("utm_source=" + reseau + "&utm_medium=" + type + (video ? "&utm_campaign=" + video : ""));
    const adresse = "https://play.google.com/store/apps/details?id=fr.novum.novum&referrer=" + ref;
    return !N.ANDROID || web ? adresse : "intent://details?id=fr.novum.novum&referrer=" + ref +
      "#Intent;scheme=market;package=com.android.vending;S.browser_fallback_url=" + encodeURIComponent(adresse) + ";end";
  };
  N.contact = RACINE + "contact.html";
  N.s = (n, fr, en) => (n > 1 ? (EN ? en || "s" : fr || "s") : "");     // pluriel
  if (EN) for (const [k, nom] of Object.entries({
    space: "Space", environment: "Environment & climate", health: "Health & medicine", physics: "Physics & chemistry", life: "Living world",
    earth: "Earth & history", mobile: "Devices & gadgets", computing: "Computing & chips", ai_software: "AI & software", mobility: "Transport",
    aerospace: "Space, aviation & defence", energy_home: "Energy & home", gaming: "Video games & consoles", tech_other: "Industry & manufacturing",
  })) N.FAM[k].nom = nom;

  // Les fiches ont leur version anglaise dans la colonne « traductions » (écrite avec la fiche, jamais traduite ici).
  const COL_EN = ",en_title:traductions->en->>title,en_summary:traductions->en->>summary,en_chapo:traductions->en->blocs->>0";
  function fiche(a) {
    const t = a.traductions && a.traductions.en;
    if (a.en_title || (t && t.title)) a.title = a.en_title || t.title;
    // Le chapô (premier bloc) est le vrai début du résumé, comme dans la version française
    const chapo = a.en_chapo || (t && Array.isArray(t.blocs) && t.blocs[0]);
    if (chapo || a.en_summary || (t && t.summary)) a.summary = chapo || a.en_summary || t.summary;
    if (a.image_credit) a.image_credit = a.image_credit.replace("Image de la vidéo", "Image from the video").replace(/^(Photo|Image) :/, "$1:");
    if (!t) return a;
    for (const k of ["avant", "decouverte", "apres"]) if (t[k]) a[k] = t[k];
    if (Array.isArray(t.mots) && t.mots.length === (a.mots || []).length) a.mots = t.mots;
    // Résumé à blocs : la traduction est la liste des textes, dans l'ordre (comme textesBlocs dans l'appli)
    const b = Array.isArray(a.blocs) ? a.blocs : [], x = Array.isArray(t.blocs) ? t.blocs : [];
    const cases = [];
    for (const c of b) {
      if (c.question) cases.push([c, "question"]);
      if (c.texte) cases.push([c, "texte"]);
      for (const i of c.items || []) { if (i.valeur) cases.push([i, "valeur"]); if (i.sens) cases.push([i, "sens"]); }
      (c.puces || []).forEach((_, k) => cases.push([c.puces, k]));
    }
    if (cases.length === x.length) cases.forEach(([o, k], i) => (o[k] = x[i]));
    return a;
  }
  function rendezVous(e) {
    const t = (e.traductions && e.traductions.en) || {}, tr = (v) => (typeof v === "string" && t[v]) || v;
    for (const k of ["title", "prevu", "pourquoi", "lieu", "lien_direct_nom"]) e[k] = tr(e[k]);
    if (e.lien_direct_nom) e.lien_direct_nom = e.lien_direct_nom.replace(/^(En direct|Direct)\s*:\s*/i, "Live: ");
    if (Array.isArray(e.pratique)) e.pratique = e.pratique.map((p) => ({ ...p, t: tr(p.t), v: tr(p.v) }));
    return e;
  }

  // ------------------------------------------------------------------ données
  N.api = async function (table, params) {
    if (!N.configOk) throw new Error("config");
    const fiches = EN && table === "advances", dates = EN && table === "upcoming_events";
    if (params.select && params.select !== "*") params = { ...params, select: params.select + (fiches ? COL_EN : dates ? ",traductions" : "") };
    const q = new URLSearchParams(params).toString();
    const r = await fetch(`${CONF.url}/rest/v1/${table}?${q}`, { headers: { apikey: CONF.cle, Authorization: "Bearer " + CONF.cle } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const lignes = await r.json();
    return fiches ? lignes.map(fiche) : dates ? lignes.map(rendezVous) : lignes;
  };
  // La base renvoie au plus 1000 lignes par demande : on enchaîne les pages si besoin.
  N.apiTout = async function (table, params, max = 5000) {
    let tout = [];
    for (let debut = 0; debut < max; debut += 1000) {
      const l = await N.api(table, { ...params, limit: "1000", offset: String(debut) });
      tout = tout.concat(l);
      if (l.length < 1000) break;
    }
    return tout;
  };
  N.COLS = "id,title,summary,family,feed,importance,published_at,source_name,image_url,image_credit,type_etude";
  N.FILS = { science: ["space", "environment", "health", "physics", "life", "earth"],
             tech: ["mobile", "computing", "ai_software", "mobility", "aerospace", "energy_home", "gaming", "tech_other"] };
  N.DESC = EN ? {
    space: "Astronomy, probes, telescopes and the night sky: what we are discovering beyond Earth.",
    environment: "Climate, oceans, biodiversity and pollution: the state of the planet, and the solutions.",
    health: "Medicine, diseases, treatments and the brain: what is changing for our health.",
    physics: "Physics, chemistry, materials, quantum science and mathematics.",
    life: "Biology, genetics, animals and plants: how living things work.",
    earth: "Geology, volcanoes, fossils and archaeology: the story of Earth and of humans.",
    mobile: "Smartphones, computers, connected objects and everyday devices.",
    computing: "Chips, processors, quantum computers and computing.",
    ai_software: "Artificial intelligence, software and online services.",
    mobility: "Cars, trains, bikes and the transport of tomorrow.",
    aerospace: "Rockets, satellites, aircraft and defence.",
    energy_home: "Energy, batteries, solar, home and appliances.",
    gaming: "Video games, consoles and virtual reality.",
    tech_other: "Robots, factories, manufacturing and industry.",
  } : {
    space: "Astronomie, sondes, télescopes et phénomènes du ciel : ce que l’on découvre au-delà de la Terre.",
    environment: "Climat, océans, biodiversité et pollution : l’état de la planète et les solutions.",
    health: "Médecine, maladies, traitements et cerveau : ce qui change pour notre santé.",
    physics: "Physique, chimie, matériaux, quantique et mathématiques.",
    life: "Biologie, génétique, animaux et plantes : comment fonctionne le vivant.",
    earth: "Géologie, volcans, fossiles et archéologie : l’histoire de la Terre et des humains.",
    mobile: "Smartphones, ordinateurs, objets connectés et appareils du quotidien.",
    computing: "Puces, processeurs, ordinateurs quantiques et informatique.",
    ai_software: "Intelligence artificielle, logiciels et services en ligne.",
    mobility: "Voitures, trains, vélos et transports de demain.",
    aerospace: "Fusées, satellites, avions et défense.",
    energy_home: "Énergie, batteries, solaire, maison et électroménager.",
    gaming: "Jeux vidéo, consoles et réalité virtuelle.",
    tech_other: "Robots, usines, fabrication et industrie.",
  };
  N.MOTS = EN ? ["", "Interesting", "Notable", "Important", "Major", "Breakthrough"] : ["", "Intéressant", "Notable", "Important", "Majeur", "Rupture"];
  N.TYPES = EN ? {
    essai_clinique: ["Clinical trial", "v"], humain: ["Human study", "v"], animal: ["Animal study", "j"],
    cellules: ["Cell study", "j"], laboratoire: ["Lab experiment", "j"], simulation: ["Simulation", "b"],
    observation: ["Observation", "b"], terrain: ["Fieldwork / dig", "b"], donnees: ["Data analysis", "b"],
    en_vente: ["On sale", "v"], annonce: ["Announced", "b"], demonstration: ["Demonstration", "j"], prototype: ["Prototype", "j"],
  } : {
    essai_clinique: ["Essai clinique", "v"], humain: ["Étude chez l’humain", "v"], animal: ["Étude chez l’animal", "j"],
    cellules: ["Étude sur des cellules", "j"], laboratoire: ["Expérience en labo", "j"], simulation: ["Simulation", "b"],
    observation: ["Observation", "b"], terrain: ["Fouilles / terrain", "b"], donnees: ["Analyse de données", "b"],
    en_vente: ["En vente", "v"], annonce: ["Annoncé", "b"], demonstration: ["Démonstration", "j"], prototype: ["Prototype", "j"],
  };
  N.EVT = EN ? {
    lancement: ["Launch", "rocket"], ciel: ["Sky", "moon"], salon: ["Trade show", "users"], decision: ["Decision", "shield"],
    sortie: ["Release", "phone"], presentation: ["Unveiling", "sparkles"], prix: ["Awards", "star"],
    mise_en_service: ["Going live", "bolt"], essai: ["Test", "flask"], arrivee: ["Arrival", "globe"],
  } : {
    lancement: ["Lancement", "rocket"], ciel: ["Ciel", "moon"], salon: ["Salon", "users"], decision: ["Décision", "shield"],
    sortie: ["Sortie", "phone"], presentation: ["Présentation", "sparkles"], prix: ["Prix", "star"],
    mise_en_service: ["Mise en service", "bolt"], essai: ["Essai", "flask"], arrivee: ["Arrivée", "globe"],
  };
  N.LIBELLES = EN ? {
    ce_qu_ils_ont_fait: ["What did they do?", "What is it?"], comment_ca_marche: ["How does it work?", "How does it work?"],
    comment_le_sait_on: ["How do we know?", "How do we know?"], sur_qui: ["Who was it tested on?", "What was it tested on?"],
    par_rapport_a_quoi: ["Compared with what?", "What is new?"], pourquoi_surprenant: ["Why is it surprising?", "Why is it surprising?"],
    explication: ["What explains it?", "What explains it?"], effets_indesirables: ["What are the side effects?", "What are the risks?"],
    cause_ou_lien: ["Cause, or just a link?", "Cause, or just a link?"], disponible: ["Available when and where?", "Price and availability"],
    qui_doute: ["Who checked it, who has doubts?", "Who checked it, who has doubts?"], avant_le_produit: ["What is missing before it can be used?", "What is missing before it becomes a product?"],
    a_quoi_ca_sert: ["What could it be used for?", "What could it be used for?"], limites: ["What we don’t know yet", "What we don’t know yet"],
    autre: ["", ""],
  } : {
    ce_qu_ils_ont_fait: ["Qu’ont-ils fait ?", "Qu’est-ce que c’est ?"], comment_ca_marche: ["Comment ça marche ?", "Comment ça marche ?"],
    comment_le_sait_on: ["Comment le sait-on ?", "Comment le sait-on ?"], sur_qui: ["Sur qui, sur combien ?", "Testé sur quoi ?"],
    par_rapport_a_quoi: ["Par rapport à quoi ?", "Qu’est-ce qui est nouveau ?"], pourquoi_surprenant: ["Pourquoi est-ce surprenant ?", "Pourquoi est-ce surprenant ?"],
    explication: ["Quelle explication ?", "Quelle explication ?"], effets_indesirables: ["Quels effets indésirables ?", "Quels risques ?"],
    cause_ou_lien: ["Cause ou simple lien ?", "Cause ou simple lien ?"], disponible: ["Disponible quand, où ?", "Prix et disponibilité"],
    qui_doute: ["Qui l’a vérifié, qui doute ?", "Qui l’a vérifié, qui doute ?"], avant_le_produit: ["Que manque-t-il avant un usage ?", "Que manque-t-il avant un produit ?"],
    a_quoi_ca_sert: ["À quoi ça pourrait servir ?", "À quoi ça pourrait servir ?"], limites: ["Ce qu’on ne sait pas encore", "Ce qu’on ne sait pas encore"],
    autre: ["", ""],
  };

  // ------------------------------------------------------------------ petits outils
  N.esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  // Seuls les liens web (https://…) sont acceptés : jamais « javascript: » ou autre.
  N.url = (u) => (/^https?:\/\/[^\s"'<>]+$/i.test(String(u || "").trim()) ? String(u).trim() : "");
  // Met en valeur des passages d'un texte brut sans jamais casser le HTML : le texte est découpé,
  // chaque morceau est échappé, puis seuls les passages trouvés sont entourés.
  N.marquer = (texte, re, entourer) => {
    texte = String(texte ?? ""); let h = "", fin = 0;
    for (const m of texte.matchAll(re)) {
      if (!m[0]) continue;
      h += N.esc(texte.slice(fin, m.index)) + entourer(N.esc(m[0]), m); fin = m.index + m[0].length;
    }
    return h + N.esc(texte.slice(fin));
  };
  N.echapRe = (t) => String(t).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  N.param = (k) => new URLSearchParams(location.search).get(k);
  N.ico = (nom, t = 20, c = "currentColor", ep = 1.9) =>
    `<svg class="ico" width="${t}" height="${t}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="${ep}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${N.ICONES[nom] || ""}</svg>`;
  N.fam = (code) => N.FAM[code] || N.FAM.tech_other;
  N.tuile = (code, t = 28, r) => {
    const f = N.fam(code);
    return `<span class="tuile" style="width:${t}px;height:${t}px;border-radius:${r ?? Math.round(t * .3)}px;background:${f.tuile}">${N.ico(f.ico, Math.round(t * .6), f.fg, 2.1)}</span>`;
  };
  N.encre = (code) => matchMedia("(prefers-color-scheme: dark)").matches ? N.fam(code).tuile : N.fam(code).encre;
  N.chipFam = (code, t = 13.5, tt = 22) => `<span class="chip-fam" style="font-size:${t}px;color:${N.encre(code)}">${N.tuile(code, tt)}${N.esc(N.fam(code).nom)}</span>`;
  N.etoiles = (n, t = 15, mot = true) => {
    n = Math.max(1, Math.min(5, n || 1));
    let s = "";
    for (let k = 0; k < 5; k++) s += `<span class="${k < n ? "on" : "off"}">★</span>`;
    return `<span class="etoiles" style="font-size:${t}px" role="img" aria-label="${L(`${n} étoile${n > 1 ? "s" : ""} sur 5 : `, `${n} out of 5 stars: `)}${N.MOTS[n]}">${s}${mot ? `<span class="note-mot">${N.MOTS[n]}</span>` : ""}</span>`;
  };
  N.badge = (code) => { const b = N.TYPES[code]; return b ? `<span class="badge ${b[1]}">${N.esc(b[0])}</span>` : ""; };
  const D = (s) => new Date(s);
  N.dateCourte = (s) => D(s).toLocaleDateString(LOC, { day: "numeric", month: "short", timeZone: "Europe/Paris" });
  N.dateLongue = (s) => D(s).toLocaleDateString(LOC, { day: "numeric", month: "long", year: "numeric", timeZone: "Europe/Paris" });
  N.jourTitre = (s) => { const t = D(s).toLocaleDateString(LOC, { weekday: "long", day: "numeric", month: "long", timeZone: "Europe/Paris" }); return t.charAt(0).toUpperCase() + t.slice(1); };
  N.joursDepuis = (s) => (Date.now() - D(s).getTime()) / 864e5;
  // Première phrase du résumé (le résumé complet contient aussi les chiffres et la suite).
  N.resumeCourt = (a, max = 170) => {
    let t = (a.summary || "").trim();
    const i = t.search(/[.!?](\s|$)/);
    if (i > 40) t = t.slice(0, i + 1);
    return t.length > max ? t.slice(0, max - 1).replace(/\s+\S*$/, "") + "…" : t;
  };
  N.lienFiche = (a) => `avancee.html?id=${encodeURIComponent(a.id)}`;
  N.meta = (a, t = 13.5) => `<div class="meta" style="font-size:${t}px">${N.etoiles(a.importance, t + 1)}<span aria-hidden="true">·</span><span>${N.esc(a.source_name || "")}</span><span aria-hidden="true">·</span><span>${N.dateCourte(a.published_at)}</span></div>`;
  N.credit = (a) => a.image_credit ? `<span class="credit">${N.esc(a.image_credit)}</span>` : "";

  // ------------------------------------------------------------------ favoris (sur cet appareil)
  const CLEF_FAV = "nova_favoris";
  N.favoris = () => { try { const f = JSON.parse(localStorage.getItem(CLEF_FAV) || "[]"); return Array.isArray(f) ? f.filter((x) => typeof x === "string") : []; } catch (e) { return []; } };
  N.estFavori = (id) => N.favoris().includes(id);
  N.basculeFavori = (id) => {
    let f = N.favoris(); f = f.includes(id) ? f.filter((x) => x !== id) : [id, ...f];
    try { localStorage.setItem(CLEF_FAV, JSON.stringify(f.slice(0, 300))); } catch (e) {}
    return f.includes(id);
  };
  N.boutonFavori = (id) => { const on = N.estFavori(id); return `<button type="button" class="favori" data-fav="${N.esc(id)}" aria-pressed="${on}" aria-label="${on ? L("Retirer des favoris", "Remove from saved") : L("Ajouter aux favoris", "Save")}">${N.ico("bookmark", 18)}</button>`; };
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-fav]");
    if (!b) return;
    ev.preventDefault();
    const on = N.basculeFavori(b.dataset.fav);
    document.querySelectorAll(`[data-fav="${CSS.escape(b.dataset.fav)}"]`).forEach((x) => { x.setAttribute("aria-pressed", on); x.setAttribute("aria-label", on ? L("Retirer des favoris", "Remove from saved") : L("Ajouter aux favoris", "Save")); });
  });

  // ------------------------------------------------------------------ cartes
  N.carte = (a, o = {}) => {
    const img = N.url(a.image_url) && !o.sansImage ? `<div class="img"><img src="${N.esc(N.url(a.image_url))}" alt="" loading="lazy">${N.credit(a)}</div>` : "";
    return `<a class="carte" href="${N.lienFiche(a)}">${img}<div class="corps"><div class="haut">${N.chipFam(a.family)}${N.badge(a.type_etude)}</div>
      <h3>${N.esc(a.title)}</h3><p>${N.esc(N.resumeCourt(a))}</p><div class="bas">${N.meta(a)}</div></div></a>`;
  };
  N.carteLarge = (a) => `<a class="carte large" href="${N.lienFiche(a)}"><div class="img"><img src="${N.esc(N.url(a.image_url))}" alt="" loading="lazy">${N.credit(a)}</div>
    <div class="corps"><div class="haut">${N.chipFam(a.family)}${N.badge(a.type_etude)}</div><h3>${N.esc(a.title)}</h3><p>${N.esc(N.resumeCourt(a, 220))}</p><div class="bas">${N.meta(a)}</div></div></a>`;
  N.ligne = (a) => `<a class="ligne" href="${N.lienFiche(a)}">${N.tuile(a.family, 34)}<div class="txt"><h3>${N.esc(a.title)}</h3>
    <div class="meta" style="font-size:12.5px">${N.etoiles(a.importance, 13.5, false)}<span>${N.esc(a.source_name || "")} · ${N.dateCourte(a.published_at)}</span></div></div></a>`;
  N.rangee = (a, surligner) => {
    const f = N.fam(a.family);
    const t = surligner ? surligner(a.title) : N.esc(a.title);
    const r = surligner ? surligner(N.resumeCourt(a, 200)) : N.esc(N.resumeCourt(a, 200));
    const vig = N.url(a.image_url) ? `<div class="vignette"><img src="${N.esc(N.url(a.image_url))}" alt="" loading="lazy"></div>` : "";
    return `<article class="carte rangee">${N.tuile(a.family, 46, 14)}<div class="txt">
      <div class="meta"><span style="font-size:13px;font-weight:800;color:${N.encre(a.family)}">${N.esc(f.nom)}</span>${N.badge(a.type_etude)}</div>
      <h3><a href="${N.lienFiche(a)}">${t}</a></h3><p>${r}</p>${N.meta(a)}</div>${vig}${N.boutonFavori(a.id)}</article>`;
  };
  N.qr = (t = 100, q = N.ORIGINE === "producthunt" ? N.QR_PH : N.QR) => `<svg class="qr" width="${t}" height="${t}" viewBox="-2 -2 ${q.n + 4} ${q.n + 4}" role="img" aria-label="${L("QR code vers NovaSTEM sur Google Play", "QR code to NovaSTEM on Google Play")}" shape-rendering="crispEdges"><path d="${q.p}" fill="#17161F"/></svg>`;
  N.badgePlay = (clair, href = N.appli("site")) => `<a class="badge-play${clair ? " clair" : ""}" href="${href}" aria-label="${L("Disponible sur Google Play", "Get it on Google Play")}">
    <svg width="26" height="28" viewBox="0 0 26 28" aria-hidden="true"><path d="M1.5 1.2 14 14 1.5 26.8c-.4-.3-.6-.8-.6-1.4V2.6c0-.6.2-1.1.6-1.4z" fill="#00D7FE"/><path d="M18.3 9.7 14 14l-12.5-12.8c.4-.3 1-.4 1.7 0z" fill="#00F076"/><path d="M18.3 18.3 3.2 26.8c-.7.4-1.3.3-1.7 0L14 14z" fill="#FF3A44"/><path d="M23.6 12.7c1 .6 1 2 0 2.6l-5.3 3L14 14l4.3-4.3z" fill="#FFD400"/></svg>
    <span><small>${L("Disponible sur", "Get it on")}</small><strong>Google Play</strong></span></a>`;
  N.secTitre = (titre, sous, lien, href) => `<div class="sec-titre"><div><h2>${titre}</h2>${sous ? `<p>${sous}</p>` : ""}</div>${lien ? `<a class="lien-fleche" href="${href}">${lien}${N.ico("arrow", 17)}</a>` : ""}</div>`;
  N.erreur = (el, msg) => { el.innerHTML = `<div class="vide">${N.ico("info", 22)}<span>${msg || L("Impossible de charger les avancées pour le moment. Vérifie ta connexion et recharge la page.", "The stories can’t be loaded right now. Check your connection and reload the page.")}</span></div>`; };

  // ------------------------------------------------------------------ en-tête et pied de page
  const LOGO = `<a class="logo" href="${N.page("./")}" aria-label="${L("NovaSTEM, accueil", "NovaSTEM, home")}"><span class="case"><span class="num">102</span><span class="no">No</span></span>va<span class="stem">STEM</span></a>`;
  const NAV = [[L("Accueil", "Home"), "./", "accueil"], [L("Sciences", "Science"), "avancees.html?fil=science", "science"], [L("Technologies", "Tech"), "avancees.html?fil=tech", "tech"],
               [L("À venir", "Coming up"), "a-venir.html", "avenir"], [L("Jouer", "Play"), "jouer.html", "jouer"], [L("Comment on note", "How we rate"), "methode.html", "methode"]]
    .map(([n, u, k]) => [n, N.page(u), k]);
  // Même page dans l'autre langue ; le choix est gardé sur l'appareil (voir langue.js)
  const autreLangue = () => {
    const f = location.pathname.split("/").pop() || "";
    if (pageAppli) { const p = new URLSearchParams(location.search); p.set("l", EN ? "fr" : "en"); return "app.html?" + p; }
    return (dansEn ? "../" : "en/") + f + location.search;
  };
  const LANGUE = `<a class="btn-rond langue" data-langue="${EN ? "fr" : "en"}" href="${N.esc(autreLangue())}" hreflang="${EN ? "fr" : "en"}" lang="${EN ? "fr" : "en"}" aria-label="${EN ? "Lire le site en français" : "Read this site in English"}" title="${EN ? "Français" : "English"}">${EN ? "FR" : "EN"}</a>`;
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-langue]"); if (!b) return;
    try { localStorage.setItem("nova_langue", b.dataset.langue); } catch (e) {}
    b.href = autreLangue();   // l'adresse peut avoir changé depuis (filtres, tri)
  });
  N.monter = function (actif) {
    const h = document.getElementById("entete");
    if (h) {
      const liens = NAV.map(([n, u, k]) => `<a href="${u}"${k === actif ? ' aria-current="page"' : ""}>${n}</a>`).join("");
      const doms = [...N.FILS.science, ...N.FILS.tech].map((f) => `<a href="${N.page("domaine.html")}?d=${f}">${N.tuile(f, 28, 14)}${N.esc(N.fam(f).nom)}</a>`).join("");
      h.className = "entete";
      h.innerHTML = `<div class="conteneur">${LOGO}<nav class="nav" aria-label="${L("Menu principal", "Main menu")}">${liens}</nav>
        <div class="droite"><form class="recherche-mini" action="${N.page("recherche.html")}" role="search">${N.ico("search", 18)}<label class="cache" for="q-entete">${L("Rechercher", "Search")}</label><input id="q-entete" name="q" placeholder="${L("Rechercher une découverte", "Search discoveries")}"></form>
        <a class="btn-rond loupe" href="${N.page("recherche.html")}" aria-label="${L("Rechercher", "Search")}">${N.ico("search", 20)}</a>
        <a class="btn-rond fav-entete" href="${N.page("favoris.html")}" aria-label="${L("Mes favoris", "Saved")}" title="${L("Mes favoris", "Saved")}"${actif === "favoris" ? ' aria-current="page"' : ""}>${N.ico("bookmark", 19)}</a>${LANGUE}
        <a class="btn plein btn-appli${N.ANDROID && !pageAppli ? " android" : ""}" href="${N.ANDROID ? N.lienPlay(N.ORIGINE || "site") : N.appli("site")}">${N.ico("phone", 17)}${L("L’appli gratuite", "Free app")}</a>
        <button type="button" class="btn-rond plein menu" aria-label="${L("Ouvrir le menu", "Open menu")}" aria-expanded="false" aria-controls="menu-mobile">${N.ico("menu", 20)}</button></div></div>
        <div class="menu-mobile" id="menu-mobile" role="dialog" aria-label="Menu"><div class="haut">${LOGO}<button type="button" class="btn-rond fermer" style="display:inline-flex;background:#2A2A35;color:#F2F1F6" aria-label="${L("Fermer le menu", "Close menu")}">${N.ico("close", 20)}</button></div>
        <form class="champ" action="${N.page("recherche.html")}" role="search">${N.ico("search", 19)}<label class="cache" for="q-menu">${L("Rechercher", "Search")}</label><input id="q-menu" name="q" placeholder="${L("Rechercher une découverte", "Search discoveries")}"></form>
        <nav aria-label="Menu">${[...NAV, [L("Mes favoris", "Saved"), N.page("favoris.html")]].map(([n, u]) => `<a href="${u}">${n}${N.ico("chevron", 20, "#A9A8B6")}</a>`).join("")}</nav>
        <span class="titre-mini">${L("Domaines", "Topics")}</span><div class="doms">${doms}</div>
        <a class="btn grand" style="margin-top:auto;background:#F2F1F6;color:#0F0F14;border:0" href="${N.appli("site")}">${N.ico("phone", 18)}${L("Installer l’appli gratuite", "Get the free app")}</a></div>`;
      const menu = h.querySelector("#menu-mobile"), ouvrir = h.querySelector(".menu");
      ouvrir.addEventListener("click", () => { menu.classList.add("ouvert"); ouvrir.setAttribute("aria-expanded", "true"); document.body.style.overflow = "hidden"; menu.querySelector(".fermer").focus(); });
      menu.querySelector(".fermer").addEventListener("click", () => { menu.classList.remove("ouvert"); ouvrir.setAttribute("aria-expanded", "false"); document.body.style.overflow = ""; ouvrir.focus(); });
    }
    const p = document.getElementById("pied");
    if (p) {
      const col = (t, l) => `<div class="col"><b>${t}</b>${l.map(([n, u]) => `<a href="${u}">${n}</a>`).join("")}</div>`;
      p.className = "pied";
      p.innerHTML = `<div class="conteneur"><div class="haut"><div style="display:flex;flex-direction:column;gap:14px">${LOGO}<p>${L("Les avancées scientifiques et technologiques du moment, résumées en français, notées de 1 à 5 étoiles et toujours reliées à leur source.", "Today’s science and tech breakthroughs, clearly summarised, rated from 1 to 5 stars and always linked to their source.")}</p></div>
        <div class="cols">${col(L("Explorer", "Explore"), [...NAV.slice(1, 5), [L("Rechercher", "Search"), N.page("recherche.html")], [L("Mes favoris", "Saved"), N.page("favoris.html")]])}
        ${col("NovaSTEM", [[L("Comment on choisit et on note", "How we choose and rate"), N.page("methode.html")], [L("L’appli Android", "The Android app"), N.appli("site")], [L("Nous écrire", "Contact us"), N.contact]])}
        ${col(L("Infos", "Legal"), [[L("Confidentialité", "Politique de confidentialité (français)"), RACINE + "confidentialite.html"], ["Privacy (English)", RACINE + "privacy.html"]])}</div></div>
        <div class="bas"><span>${L("Résumés générés par une IA à partir des sources indiquées · l’article source fait foi.", "Summaries written by AI from the sources listed · the source article always prevails.")}</span><span>© 2026 NovaSTEM · Jupiter Dynamics</span></div></div>`;
    }
  };
})(window.NOVA);
