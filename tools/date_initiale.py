#!/usr/bin/env python3
"""Scrie o singură dată data/companies.json: datele din vechiul EuroTech Atlas (cele 44 de companii în română și cele
20 din versiunea în engleză), corectate și completate. După asta, data/companies.json e sursa: acolo se adaugă și se
corectează intrările, iar tools/build.py face site-ul din el. Nu se mai rulează (ar suprascrie corecturile)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "companies.json")
if os.path.exists(OUT) and "--force" not in sys.argv:
    sys.exit("data/companies.json există deja; e sursa datelor. Folosește --force doar dacă vrei să-l refaci de la zero.")

AZI = "2026-12-07"

# (nume, adresa, țara, orașul, anul, categoria, descrierea, produse, open source, licența, se poate găzdui,
#  înlocuiește, proprietar (nume, țară) sau None, data adăugării)
# open source: "yes" (tot codul), "partly" (aplicațiile, nu și serviciul), "no"
E = [
    # ---- cloud și găzduire
    ("Hetzner", "https://www.hetzner.com", "DE", "Gunzenhausen", 1997, "cloud", "Dedicated servers, cloud servers, storage and web hosting from its own data centres in Germany and Finland.", ["Cloud", "Dedicated servers", "Storage Box"], "no", "", False, ["AWS", "DigitalOcean", "Linode"], None, "2025-01-20"),
    ("OVHcloud", "https://www.ovhcloud.com", "FR", "Roubaix", 1999, "cloud", "Europe's largest cloud provider by data centre footprint: bare-metal servers, public and private cloud, web hosting and domains.", ["Bare metal", "Public Cloud", "Web hosting"], "no", "", False, ["AWS", "Google Cloud", "Azure"], None, AZI),
    ("Scaleway", "https://www.scaleway.com", "FR", "Paris", 1999, "cloud", "Cloud platform of the iliad group: virtual machines, object storage, managed Kubernetes and GPUs for AI.", ["Instances", "Object Storage", "Kapsule"], "no", "", False, ["AWS", "Google Cloud"], None, AZI),
    ("Exoscale", "https://www.exoscale.com", "CH", "Lausanne", 2011, "cloud", "Swiss cloud provider, part of the A1 Group, with compute, object storage and managed databases in European zones.", ["Compute", "Object Storage", "DBaaS"], "no", "", False, ["AWS", "DigitalOcean"], None, AZI),
    ("UpCloud", "https://upcloud.com", "FI", "Helsinki", 2012, "cloud", "Finnish cloud provider known for fast cloud servers, with managed databases, Kubernetes and object storage.", ["Cloud Servers", "Managed Kubernetes"], "no", "", False, ["AWS", "DigitalOcean", "Linode"], None, AZI),
    ("Elastx", "https://elastx.se", "SE", "Stockholm", None, "cloud", "Swedish OpenStack cloud with data centres in Sweden, aimed at companies with strict data protection needs.", ["OpenStack Cloud", "Kubernetes"], "no", "", False, ["AWS", "Azure"], None, AZI),
    ("Cyso Cloud", "https://cyso.com", "NL", "Alkmaar", None, "cloud", "Dutch OpenStack cloud, known until 2025 as Fuga Cloud, running only in data centres in the Netherlands.", ["Cyso Cloud"], "no", "", False, ["AWS", "Azure"], None, AZI),
    ("IONOS", "https://www.ionos.com", "DE", "Montabaur", 1988, "cloud", "Web hosting, domains and cloud services for small businesses, part of the United Internet group.", ["Web hosting", "Domains", "IONOS Cloud"], "no", "", False, ["GoDaddy", "AWS"], None, AZI),
    ("Infomaniak", "https://www.infomaniak.com", "CH", "Geneva", None, "cloud", "Swiss hosting and cloud company with its own office suite, mail and storage, run on renewable energy.", ["kSuite", "kDrive", "Public Cloud"], "partly", "", False, ["Google Workspace", "Dropbox"], None, AZI),
    ("Schwarz Digits", "https://schwarz-digits.de", "DE", "Neckarsulm", 2023, "cloud", "Digital arm of the Schwarz Group (Lidl, Kaufland): the STACKIT cloud and the XM Cyber security platform.", ["STACKIT", "XM Cyber"], "no", "", False, ["AWS", "Azure"], None, AZI),

    # ---- e-mail
    ("Proton", "https://proton.me", "CH", "Geneva", 2014, "email", "Encrypted email, calendar, cloud storage, VPN and password manager, under Swiss privacy law.", ["Proton Mail", "Proton Drive", "Proton VPN", "Proton Pass"], "partly", "GPL-3.0", False, ["Gmail", "Google Drive", "NordVPN", "1Password"], None, "2025-01-15"),
    ("Tuta", "https://tuta.com", "DE", "Hanover", 2011, "email", "End-to-end encrypted email and calendar, formerly Tutanota, with open-source apps.", ["Tuta Mail", "Tuta Calendar"], "partly", "GPL-3.0", False, ["Gmail", "Outlook", "Google Calendar"], None, "2025-01-15"),
    ("mailbox.org", "https://mailbox.org", "DE", "Berlin", 2014, "email", "Ad-free email with calendar, contacts, storage and office tools, run by Heinlein Support.", ["Mail", "Drive", "Video calls"], "no", "", False, ["Gmail", "Outlook"], None, "2025-03-01"),
    ("Posteo", "https://posteo.de", "DE", "Berlin", 2009, "email", "Green, ad-free email that can be paid for anonymously, with calendar and address book.", ["Mail", "Calendar"], "no", "", False, ["Gmail", "Outlook"], None, AZI),

    # ---- mesagerie și rețele sociale
    ("Element", "https://element.io", "GB", "London", 2017, "messaging", "Secure chat and video calls built on Matrix, the open standard for decentralised communication; used by governments across Europe.", ["Element", "Element Server Suite"], "yes", "AGPL-3.0", True, ["Slack", "Discord", "Microsoft Teams"], None, "2025-01-15"),
    ("Threema", "https://threema.ch", "CH", "Pfäffikon SZ", 2012, "messaging", "Private messenger that needs no phone number or email, with open-source apps.", ["Threema", "Threema Work"], "partly", "AGPL-3.0", False, ["WhatsApp", "Telegram"], None, AZI),
    ("Wire", "https://wire.com", "CH", "Zug", 2012, "messaging", "End-to-end encrypted messaging, calls and file sharing for teams and organisations.", ["Wire"], "yes", "GPL-3.0", True, ["Slack", "Microsoft Teams"], None, AZI),
    ("Olvid", "https://olvid.io", "FR", "Paris", 2019, "messaging", "Encrypted messenger without phone numbers or a central directory, certified by the French security agency ANSSI.", ["Olvid"], "partly", "AGPL-3.0", False, ["WhatsApp", "Signal"], None, AZI),
    ("Mastodon", "https://joinmastodon.org", "DE", "Berlin", 2016, "messaging", "Decentralised social network of independent servers in the fediverse, developed by the non-profit Mastodon gGmbH.", ["Mastodon"], "yes", "AGPL-3.0", True, ["X", "Threads"], None, AZI),
    ("BeReal", "https://bereal.com", "FR", "Paris", 2020, "messaging", "Photo-sharing app that asks everyone to post one unfiltered photo at the same random moment each day; owned by Voodoo.", ["BeReal"], "no", "", False, ["Instagram"], None, AZI),
    ("XING", "https://www.xing.com", "DE", "Hamburg", 2003, "messaging", "Professional network for German-speaking countries, focused on jobs and recruiting, run by New Work SE.", ["XING"], "no", "", False, ["LinkedIn"], None, AZI),

    # ---- birou și colaborare
    ("Nextcloud", "https://nextcloud.com", "DE", "Stuttgart", 2016, "office", "Self-hosted platform for files, calendar, contacts, chat, video calls and office documents.", ["Nextcloud Hub", "Nextcloud Talk", "Nextcloud Office"], "yes", "AGPL-3.0", True, ["Google Drive", "Dropbox", "Microsoft 365"], None, "2025-01-15"),
    ("Collabora", "https://www.collaboraonline.com", "GB", "Cambridge", 2005, "office", "Collabora Online, the LibreOffice-based office suite for editing documents together in the browser.", ["Collabora Online", "Collabora Office"], "yes", "MPL-2.0", True, ["Google Docs", "Microsoft 365"], None, "2025-02-10"),
    ("The Document Foundation", "https://www.libreoffice.org", "DE", "Berlin", 2010, "office", "Non-profit foundation behind LibreOffice, the free office suite used by millions of people and public bodies.", ["LibreOffice"], "yes", "MPL-2.0", False, ["Microsoft Office"], None, AZI),
    ("CryptPad", "https://cryptpad.org", "FR", "Paris", 2016, "office", "End-to-end encrypted collaborative documents, spreadsheets, forms and whiteboards, developed by XWiki SAS.", ["CryptPad"], "yes", "AGPL-3.0", True, ["Google Docs", "Google Forms"], None, AZI),
    ("ONLYOFFICE", "https://www.onlyoffice.com", "LV", "Riga", 2009, "office", "Office suite for documents, spreadsheets and presentations, with Microsoft Office compatibility, by Ascensio System SIA.", ["Docs", "DocSpace", "Desktop Editors"], "yes", "AGPL-3.0", True, ["Microsoft 365", "Google Docs"], None, AZI),

    # ---- unelte pentru programatori
    ("Codeberg", "https://codeberg.org", "DE", "Berlin", 2019, "dev", "Non-profit, community-run Git hosting powered by Forgejo, run by the association Codeberg e.V.", ["Codeberg", "Codeberg Pages"], "yes", "", False, ["GitHub", "GitLab.com"], None, "2025-02-01"),
    ("Forgejo", "https://forgejo.org", "DE", "Berlin", 2022, "dev", "Self-hosted software forge with Git, issues, pull requests and CI, a community project under Codeberg e.V.", ["Forgejo"], "yes", "GPL-3.0", True, ["GitHub", "GitLab"], None, "2025-03-01"),
    ("JetBrains", "https://www.jetbrains.com", "CZ", "Prague", 2000, "dev", "Developer tools including IntelliJ IDEA, PyCharm and the Kotlin programming language.", ["IntelliJ IDEA", "PyCharm", "Kotlin"], "partly", "Apache-2.0", False, ["Visual Studio", "VS Code"], None, AZI),

    # ---- sisteme de operare și medii desktop
    ("SUSE", "https://www.suse.com", "DE", "Nuremberg", 1992, "os", "Enterprise Linux, Kubernetes management (Rancher) and the sponsor of the openSUSE community distribution.", ["SUSE Linux Enterprise", "Rancher", "openSUSE"], "yes", "GPL-2.0", True, ["Red Hat Enterprise Linux", "Windows Server"], None, AZI),
    ("Canonical", "https://canonical.com", "GB", "London", 2004, "os", "The company behind Ubuntu, one of the most widely used Linux distributions on desktops, servers and in the cloud.", ["Ubuntu", "Snap", "MAAS"], "yes", "GPL-3.0", True, ["Windows", "macOS"], None, AZI),
    ("KDE", "https://kde.org", "DE", "Berlin", 1996, "os", "International free software community behind the Plasma desktop and hundreds of apps, backed by KDE e.V.", ["Plasma", "Krita", "Kdenlive"], "yes", "GPL-2.0", False, ["Windows", "macOS"], None, AZI),
    ("Murena", "https://murena.com", "FR", "Paris", 2021, "os", "De-Googled smartphones and cloud running /e/OS, an Android-based system without Google services.", ["/e/OS", "Murena Workspace"], "yes", "GPL-3.0", False, ["Android with Google", "iOS"], None, AZI),
    ("Jolla", "https://jolla.com", "FI", "Tampere", 2011, "os", "Finnish company behind Sailfish OS, a mobile operating system independent of Google and Apple.", ["Sailfish OS", "Jolla Mind2"], "partly", "", False, ["Android", "iOS"], None, AZI),

    # ---- navigatoare și căutare
    ("Vivaldi", "https://vivaldi.com", "NO", "Oslo", 2015, "web", "Highly customisable web browser with built-in mail, calendar and tracker blocking.", ["Vivaldi Browser", "Vivaldi Mail"], "partly", "", False, ["Chrome", "Edge"], None, "2025-01-15"),
    ("Opera", "https://www.opera.com", "NO", "Oslo", 1995, "web", "Web browsers for desktop and mobile, including Opera GX for gamers; majority-owned by Kunlun Tech.", ["Opera", "Opera GX", "Opera Mini"], "no", "", False, ["Chrome", "Edge"], ("Kunlun Tech", "CN"), AZI),
    ("Ecosia", "https://www.ecosia.org", "DE", "Berlin", 2009, "web", "Search engine that uses its profits for climate action and has funded the planting of more than 200 million trees.", ["Ecosia Search", "Ecosia Browser"], "no", "", False, ["Google Search", "Bing"], None, AZI),
    ("Qwant", "https://www.qwant.com", "FR", "Paris", 2011, "web", "Privacy-friendly search engine that does not track its users; builds a European search index with Ecosia.", ["Qwant Search", "Qwant Junior"], "no", "", False, ["Google Search", "Bing"], None, AZI),
    ("Startpage", "https://www.startpage.com", "NL", "", 2006, "web", "Private search engine that shows Google results without tracking or profiling its users.", ["Startpage Search"], "no", "", False, ["Google Search"], None, "2025-02-01"),
    ("Mojeek", "https://www.mojeek.com", "GB", "Brighton", 2004, "web", "Independent search engine with its own index, built without tracking.", ["Mojeek Search"], "no", "", False, ["Google Search", "Bing"], None, AZI),

    # ---- securitate și confidențialitate
    ("Mullvad VPN", "https://mullvad.net", "SE", "Gothenburg", 2009, "security", "VPN that asks for no email or personal details, can be paid for in cash and has open-source apps.", ["Mullvad VPN", "Mullvad Browser"], "partly", "GPL-3.0", False, ["NordVPN", "ExpressVPN"], None, "2025-01-15"),
    ("Quad9", "https://quad9.net", "CH", "Zurich", 2016, "security", "Free, non-profit DNS resolver that blocks malicious domains and keeps no personal data.", ["Quad9 DNS"], "no", "", False, ["Google Public DNS", "Cloudflare DNS"], None, "2025-02-01"),
    ("Bitdefender", "https://www.bitdefender.com", "RO", "Bucharest", 2001, "security", "Antivirus and cybersecurity for homes and businesses, one of the largest security companies in Europe.", ["Total Security", "GravityZone"], "no", "", False, ["Norton", "McAfee"], None, AZI),
    ("ESET", "https://www.eset.com", "SK", "Bratislava", 1992, "security", "Slovak antivirus and endpoint security company, known for the NOD32 antivirus engine.", ["ESET NOD32", "ESET PROTECT"], "no", "", False, ["Norton", "McAfee"], None, AZI),
    ("F-Secure", "https://www.f-secure.com", "FI", "Helsinki", 1988, "security", "Finnish consumer security: antivirus, VPN, identity protection and scam protection.", ["F-Secure Total"], "no", "", False, ["Norton", "McAfee"], None, AZI),
    ("Passbolt", "https://www.passbolt.com", "LU", "Luxembourg", 2016, "security", "Open-source password manager built for teams, which can be self-hosted.", ["Passbolt"], "yes", "AGPL-3.0", True, ["1Password", "LastPass"], None, AZI),
    ("Vaultwarden", "https://github.com/dani-garcia/vaultwarden", "ES", "", 2018, "security", "Lightweight, self-hosted server compatible with the Bitwarden apps; a community project started in Spain.", ["Vaultwarden"], "yes", "AGPL-3.0", True, ["LastPass", "1Password"], None, "2025-01-20"),

    # ---- inteligență artificială
    ("DeepL", "https://www.deepl.com", "DE", "Cologne", 2017, "ai", "AI translation and writing assistant, often rated more accurate than the big American services.", ["DeepL Translator", "DeepL Write"], "no", "", False, ["Google Translate"], None, "2025-02-01"),
    ("Mistral AI", "https://mistral.ai", "FR", "Paris", 2023, "ai", "Large language models, many of them with open weights, and the Le Chat assistant.", ["Le Chat", "Mistral Large", "Codestral"], "partly", "Apache-2.0", True, ["ChatGPT", "Claude", "Gemini"], None, AZI),
    ("Aleph Alpha", "https://aleph-alpha.com", "DE", "Heidelberg", 2019, "ai", "Sovereign AI for companies and public administration, with models run in Europe.", ["PhariaAI"], "no", "", False, ["Azure OpenAI"], None, AZI),
    ("Black Forest Labs", "https://bfl.ai", "DE", "Freiburg", 2024, "ai", "Image generation models (FLUX), founded by the researchers behind Stable Diffusion.", ["FLUX"], "partly", "", True, ["Midjourney", "DALL·E"], None, AZI),
    ("Synthesia", "https://www.synthesia.io", "GB", "London", 2017, "ai", "AI video generation with digital presenters, used for training and corporate videos.", ["Synthesia"], "no", "", False, ["HeyGen"], None, AZI),

    # ---- muzică, video, streaming
    ("Spotify", "https://www.spotify.com", "SE", "Stockholm", 2006, "media", "Music and podcast streaming service, the most used in the world.", ["Spotify"], "no", "", False, ["Apple Music", "YouTube Music"], None, "2025-02-01"),
    ("Deezer", "https://www.deezer.com", "FR", "Paris", 2007, "media", "Music streaming service with more than 100 million tracks, available in over 180 countries.", ["Deezer"], "no", "", False, ["Apple Music", "YouTube Music"], None, AZI),
    ("Qobuz", "https://www.qobuz.com", "FR", "Paris", 2007, "media", "High-resolution music streaming and download store, with editorial content written by music journalists.", ["Qobuz"], "no", "", False, ["Apple Music", "Amazon Music"], None, AZI),
    ("SoundCloud", "https://soundcloud.com", "DE", "Berlin", 2007, "media", "Audio platform where independent artists upload and share their music.", ["SoundCloud", "SoundCloud for Artists"], "no", "", False, ["YouTube Music"], None, AZI),
    ("Tidal", "https://tidal.com", "NO", "Oslo", 2014, "media", "Hi-fi music streaming service that started in Norway; majority-owned by Block since 2021.", ["Tidal"], "no", "", False, ["Apple Music", "Amazon Music"], ("Block", "US"), AZI),
    ("BBC iPlayer", "https://www.bbc.co.uk/iplayer", "GB", "London", 2007, "media", "The BBC's streaming service for live TV and programmes on demand in the United Kingdom.", ["BBC iPlayer", "BBC Sounds"], "no", "", False, ["Netflix", "YouTube"], None, AZI),
    ("MUBI", "https://mubi.com", "GB", "London", 2007, "media", "Streaming service, film distributor and producer for carefully chosen arthouse cinema.", ["MUBI"], "no", "", False, ["Netflix"], None, AZI),
    ("Dailymotion", "https://www.dailymotion.com", "FR", "Paris", 2005, "media", "Video-sharing platform, part of the Canal+ group.", ["Dailymotion"], "no", "", False, ["YouTube"], None, AZI),

    # ---- hărți
    ("Organic Maps", "https://organicmaps.app", "EE", "Tallinn", 2021, "maps", "Offline maps for hiking, cycling and driving, based on OpenStreetMap, with no ads or tracking.", ["Organic Maps"], "yes", "Apache-2.0", False, ["Google Maps", "Apple Maps"], None, "2025-02-10"),
    ("OsmAnd", "https://osmand.net", "NL", "", 2010, "maps", "Offline maps and navigation based on OpenStreetMap, with detailed hiking and nautical features.", ["OsmAnd"], "yes", "GPL-3.0", False, ["Google Maps"], None, AZI),
    ("HERE Technologies", "https://www.here.com", "NL", "Amsterdam", 2012, "maps", "Map data and location services for cars, logistics and apps, owned mostly by German carmakers.", ["HERE WeGo", "HERE platform"], "no", "", False, ["Google Maps Platform"], None, AZI),
    ("TomTom", "https://www.tomtom.com", "NL", "Amsterdam", 1991, "maps", "Maps, traffic data and navigation software for carmakers and developers.", ["TomTom Maps", "TomTom GO"], "no", "", False, ["Google Maps"], None, AZI),

    # ---- statistici pentru site-uri
    ("Plausible Analytics", "https://plausible.io", "EE", "Tallinn", 2019, "analytics", "Simple, privacy-friendly website analytics without cookies, which can also be self-hosted.", ["Plausible"], "yes", "AGPL-3.0", True, ["Google Analytics"], None, "2025-01-20"),
    ("Simple Analytics", "https://www.simpleanalytics.com", "NL", "Amsterdam", 2018, "analytics", "Website analytics that collect no personal data and need no cookie banner.", ["Simple Analytics"], "no", "", False, ["Google Analytics"], None, AZI),

    # ---- telefoane și dispozitive
    ("Fairphone", "https://www.fairphone.com", "NL", "Amsterdam", 2013, "devices", "Modular smartphones and headphones designed to be repaired, made with fairer materials.", ["Fairphone 6", "Fairbuds"], "no", "", False, ["iPhone", "Samsung Galaxy"], None, AZI),
    ("SHIFT", "https://www.shiftphones.com", "DE", "Wabern", 2014, "devices", "Repairable, modular smartphones developed by a family company in Germany.", ["SHIFTphone 8"], "no", "", False, ["iPhone", "Samsung Galaxy"], None, AZI),
    ("HMD", "https://www.hmd.com", "FI", "Espoo", 2016, "devices", "Finnish maker of Nokia-branded and HMD phones, including repairable models.", ["HMD phones", "Nokia phones"], "no", "", False, ["Samsung Galaxy", "Xiaomi"], None, AZI),
    ("Nothing", "https://nothing.tech", "GB", "London", 2020, "devices", "Smartphones and earbuds with a transparent design, founded by Carl Pei.", ["Phone (3)", "Ear"], "no", "", False, ["iPhone", "Samsung Galaxy"], None, AZI),
    ("Gigaset", "https://www.gigaset.com", "DE", "Bocholt", None, "devices", "Cordless phones and smartphones assembled in Germany; the business has belonged to VTech since 2024.", ["Cordless phones", "Gigaset GS smartphones"], "no", "", False, ["Panasonic"], ("VTech", "HK"), AZI),
    ("Allview", "https://www.allview.ro", "RO", "Brașov", 2002, "devices", "Romanian brand of phones, tablets, TVs and home appliances, run by Visual Fan, which also works in energy and electric vehicles.", ["Smartphones", "Tablets", "TVs"], "no", "", False, ["Samsung", "Xiaomi"], None, AZI),
    ("Maxcom", "https://maxcom.pl", "PL", "Tychy", None, "devices", "Polish maker of phones for seniors, smartphones and smartwatches.", ["Mobile phones", "Smartwatches"], "no", "", False, ["Samsung", "Xiaomi"], None, AZI),
    ("Raspberry Pi", "https://www.raspberrypi.com", "GB", "Cambridge", 2012, "devices", "Low-cost single-board computers for learning, hobby projects and industry.", ["Raspberry Pi 5", "Raspberry Pi Pico"], "partly", "", False, ["Intel NUC"], None, AZI),
    ("TUXEDO Computers", "https://www.tuxedocomputers.com", "DE", "Augsburg", 2004, "devices", "Laptops and desktops built for Linux, assembled and supported in Germany.", ["TUXEDO laptops", "TUXEDO OS"], "partly", "", False, ["Dell", "Lenovo"], None, AZI),
    ("Slimbook", "https://slimbook.com", "ES", "Valencia", 2015, "devices", "Spanish laptops and mini PCs that ship with Linux.", ["Slimbook laptops"], "no", "", False, ["Dell", "Lenovo"], None, AZI),
    ("Teenage Engineering", "https://teenage.engineering", "SE", "Stockholm", 2005, "devices", "Synthesizers, speakers and design objects, known for the OP-1.", ["OP-1", "Pocket Operators"], "no", "", False, ["Korg", "Roland"], None, AZI),
    ("Logitech", "https://www.logitech.com", "CH", "Lausanne", 1981, "devices", "Mice, keyboards, webcams and gaming accessories; founded in Switzerland.", ["MX series", "Logitech G"], "no", "", False, ["Microsoft accessories"], None, AZI),
    ("Bang & Olufsen", "https://www.bang-olufsen.com", "DK", "Struer", 1925, "devices", "Danish high-end speakers, headphones and televisions.", ["Beosound", "Beoplay"], "no", "", False, ["Bose", "Sonos"], None, AZI),

    # ---- semiconductori
    ("ASML", "https://www.asml.com", "NL", "Veldhoven", 1984, "chips", "The only maker of the EUV lithography machines needed to produce the most advanced chips.", ["EUV lithography", "DUV lithography"], "no", "", False, [], None, AZI),
    ("Infineon", "https://www.infineon.com", "DE", "Neubiberg", 1999, "chips", "Semiconductors for cars, power systems and security; formerly the chip division of Siemens.", ["Power semiconductors", "Microcontrollers"], "no", "", False, ["Texas Instruments"], None, AZI),
    ("STMicroelectronics", "https://www.st.com", "CH", "Geneva", 1987, "chips", "French-Italian chipmaker of microcontrollers (STM32), sensors and power chips.", ["STM32", "Sensors"], "no", "", False, ["Texas Instruments", "Microchip"], None, AZI),
    ("NXP Semiconductors", "https://www.nxp.com", "NL", "Eindhoven", 2006, "chips", "Chips for cars, contactless payments (NFC) and industry; formerly part of Philips.", ["NFC", "i.MX", "Automotive chips"], "no", "", False, ["Qualcomm"], None, AZI),
    ("Arm", "https://www.arm.com", "GB", "Cambridge", 1990, "chips", "Designs the processor architecture used in almost every smartphone; majority-owned by SoftBank.", ["Cortex", "Neoverse"], "no", "", False, ["Intel x86"], ("SoftBank", "JP"), AZI),
    ("Nordic Semiconductor", "https://www.nordicsemi.com", "NO", "Trondheim", 1983, "chips", "Low-power wireless chips for Bluetooth, Thread and cellular IoT devices.", ["nRF52", "nRF54"], "no", "", False, ["Texas Instruments"], None, AZI),

    # ---- telecomunicații și rețele
    ("Nokia", "https://www.nokia.com", "FI", "Espoo", 1865, "network", "Mobile and fixed network equipment, 5G and Nokia Bell Labs; Nokia phones are made by HMD.", ["5G networks", "Nokia Bell Labs"], "no", "", False, ["Cisco", "Huawei"], None, AZI),
    ("Ericsson", "https://www.ericsson.com", "SE", "Stockholm", 1876, "network", "Mobile network equipment and software, one of the world's largest suppliers of 5G.", ["Ericsson Radio System", "5G Core"], "no", "", False, ["Huawei", "Cisco"], None, AZI),

    # ---- software pentru afaceri
    ("SAP", "https://www.sap.com", "DE", "Walldorf", 1972, "business", "Business software (ERP) for finance, supply chain and human resources, used by most large companies.", ["S/4HANA", "SuccessFactors"], "no", "", False, ["Oracle", "Microsoft Dynamics"], None, AZI),
    ("Dassault Systèmes", "https://www.3ds.com", "FR", "Vélizy-Villacoublay", 1981, "business", "3D design and product lifecycle software, including CATIA and SOLIDWORKS.", ["CATIA", "SOLIDWORKS", "3DEXPERIENCE"], "no", "", False, ["Autodesk", "PTC"], None, AZI),
    ("Software AG", "https://www.softwareag.com", "DE", "Darmstadt", 1969, "business", "Integration, API management and data software; owned by the US investor Silver Lake since 2023.", ["webMethods", "Adabas"], "no", "", False, ["MuleSoft"], ("Silver Lake", "US"), AZI),
    ("Sage", "https://www.sage.com", "GB", "Newcastle upon Tyne", 1981, "business", "Accounting, payroll and business management software for small and medium companies.", ["Sage Accounting", "Sage Intacct"], "no", "", False, ["QuickBooks", "Xero"], None, AZI),
    ("Asseco", "https://asseco.com", "PL", "Rzeszów", 1991, "business", "One of Europe's largest software groups, for banking, public administration and healthcare.", ["Banking software", "ERP"], "no", "", False, ["Oracle"], None, AZI),
    ("Hexagon", "https://hexagon.com", "SE", "Stockholm", 1975, "business", "Measurement, sensor and software technology for industry, construction and mapping.", ["Leica Geosystems", "Hexagon Manufacturing Intelligence"], "no", "", False, ["Trimble"], None, AZI),
    ("Celonis", "https://www.celonis.com", "DE", "Munich", 2011, "business", "Process mining software that finds inefficiencies in a company's business processes.", ["Celonis Platform"], "no", "", False, [], None, AZI),
    ("Personio", "https://www.personio.com", "DE", "Munich", 2015, "business", "HR software for small and medium companies: recruiting, absences, payroll and performance.", ["Personio"], "no", "", False, ["Workday", "BambooHR"], None, AZI),
    ("UiPath", "https://www.uipath.com", "RO", "Bucharest", 2005, "business", "Robotic process automation software, founded in Bucharest; today headquartered in New York.", ["UiPath Platform"], "no", "", False, ["Microsoft Power Automate"], None, AZI),

    # ---- plăți și finanțe
    ("Adyen", "https://www.adyen.com", "NL", "Amsterdam", 2006, "fintech", "Payment platform for online and in-store payments, used by many global brands.", ["Adyen payments"], "no", "", False, ["Stripe", "PayPal"], None, AZI),
    ("Mollie", "https://www.mollie.com", "NL", "Amsterdam", 2004, "fintech", "Simple online payments for small and medium businesses across Europe.", ["Mollie Payments"], "no", "", False, ["Stripe", "PayPal"], None, AZI),
    ("Klarna", "https://www.klarna.com", "SE", "Stockholm", 2005, "fintech", "Payments and shopping app known for buy now, pay later.", ["Klarna app", "Pay in 3"], "no", "", False, ["PayPal", "Afterpay"], None, AZI),
    ("Revolut", "https://www.revolut.com", "GB", "London", 2015, "fintech", "Banking app with multi-currency accounts, cards, savings and investments.", ["Revolut"], "no", "", False, ["PayPal", "Cash App"], None, AZI),
    ("Wise", "https://wise.com", "GB", "London", 2011, "fintech", "International money transfers and multi-currency accounts at the real exchange rate.", ["Wise Account", "Wise Business"], "no", "", False, ["PayPal", "Western Union"], None, AZI),
    ("N26", "https://n26.com", "DE", "Berlin", 2013, "fintech", "Mobile bank with a full German banking licence, available in many European countries.", ["N26"], "no", "", False, ["Chime"], None, AZI),

    # ---- cumpărături și călătorii
    ("Zalando", "https://www.zalando.com", "DE", "Berlin", 2008, "commerce", "Online fashion and lifestyle platform in more than 25 European countries.", ["Zalando", "Lounge by Zalando"], "no", "", False, ["Amazon Fashion", "Shein"], None, AZI),
    ("Vinted", "https://www.vinted.com", "LT", "Vilnius", 2008, "commerce", "Marketplace for buying and selling second-hand clothes and other items.", ["Vinted"], "no", "", False, ["eBay", "Depop"], None, AZI),
    ("Bolt", "https://bolt.eu", "EE", "Tallinn", 2013, "commerce", "Ride-hailing, scooters, car sharing and food delivery in more than 50 countries.", ["Bolt Rides", "Bolt Food"], "no", "", False, ["Uber", "Uber Eats"], None, AZI),
    ("Booking.com", "https://www.booking.com", "NL", "Amsterdam", 1996, "commerce", "Online travel agency for accommodation, flights and car rental; owned by the US group Booking Holdings.", ["Booking.com"], "no", "", False, ["Expedia", "Airbnb"], ("Booking Holdings", "US"), AZI),

    # ---- jocuri
    ("CD PROJEKT", "https://www.cdprojekt.com", "PL", "Warsaw", 1994, "games", "Developer of The Witcher and Cyberpunk 2077 and owner of the GOG store for DRM-free games.", ["The Witcher", "Cyberpunk 2077", "GOG"], "no", "", False, ["Steam"], None, AZI),
    ("Ubisoft", "https://www.ubisoft.com", "FR", "Saint-Mandé", 1986, "games", "Video game publisher of Assassin's Creed, Far Cry and Just Dance.", ["Assassin's Creed", "Far Cry"], "no", "", False, ["Electronic Arts"], None, AZI),
    ("Larian Studios", "https://larian.com", "BE", "Ghent", 1996, "games", "Independent game studio behind Baldur's Gate 3 and the Divinity series.", ["Baldur's Gate 3", "Divinity: Original Sin"], "no", "", False, [], None, AZI),
    ("Paradox Interactive", "https://www.paradoxinteractive.com", "SE", "Stockholm", 2004, "games", "Publisher and developer of grand strategy games such as Europa Universalis and Crusader Kings.", ["Europa Universalis", "Crusader Kings", "Cities: Skylines"], "no", "", False, [], None, AZI),
    ("Remedy Entertainment", "https://www.remedygames.com", "FI", "Espoo", 1995, "games", "Finnish studio behind Max Payne, Control and Alan Wake.", ["Alan Wake 2", "Control"], "no", "", False, [], None, AZI),
    ("Supercell", "https://supercell.com", "FI", "Helsinki", 2010, "games", "Mobile game studio behind Clash of Clans and Brawl Stars; majority-owned by Tencent.", ["Clash of Clans", "Brawl Stars"], "no", "", False, [], ("Tencent", "CN"), AZI),
]

CATEGORII = {
    "cloud": "Cloud & hosting", "email": "Email", "messaging": "Messaging & social", "office": "Office & collaboration",
    "dev": "Developer tools", "os": "Operating systems & desktops", "web": "Browsers & search",
    "security": "Security & privacy", "ai": "Artificial intelligence", "media": "Music, video & streaming",
    "maps": "Maps & navigation", "analytics": "Web analytics", "devices": "Phones & devices", "chips": "Semiconductors",
    "network": "Telecom & networking", "business": "Business software", "fintech": "Payments & finance",
    "commerce": "Shopping & travel", "games": "Games",
}


def slug(nume):
    import re
    import unicodedata
    s = unicodedata.normalize("NFKD", nume).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


lista = []
for (n, u, t, o, a, c, d, p, os_, lic, sh, inl, prop, ad) in E:
    assert c in CATEGORII, n
    lista.append({
        "slug": slug(n), "name": n, "url": u, "country": t, "city": o, "founded": a, "category": c,
        "description": d, "products": p, "open_source": os_, "license": lic, "self_hostable": sh,
        "replaces": inl, "owner": {"name": prop[0], "country": prop[1]} if prop else None,
        "added": ad, "checked": AZI,
    })
assert len({x["slug"] for x in lista}) == len(lista)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"categories": CATEGORII, "companies": sorted(lista, key=lambda x: x["name"].lower())}, f, ensure_ascii=False, indent=2)
print(len(lista), "intrări")
