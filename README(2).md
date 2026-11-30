SWIS is an open-source, browser-controlled memory editing utility powered by Python and Flask. Designed as a clean, modern alternative to traditional desktop memory scanners, SWIS lets you attach to local Windows processes, filter active RAM regions for specific values, and modify variables in real time through a responsive dark-mode web interface.

Key Features

• Targeted Memory Scanning: Queries active read/write virtual memory pages (MEM_COMMIT / PAGE_READWRITE) for fast, low-overhead 4-byte integer lookups.
• Iterative Filtering: Supports multi-pass scanning (First Scan and Next Scan) to narrow down thousands of memory addresses to exact dynamic variables.
• Live Value Modification: Overwrites located memory addresses on the fly with real-time status feedback.
• Modern Web UI: Clean HTML5/CSS3/JS frontend featuring a custom vector logo, address preview table, and one-click scan resets.

Tech Stack

• Backend: Python, pymem (Windows API memory wrapper), Flask
• Frontend: HTML5, CSS3, Vanilla JavaScript (Fetch API), Inline SVG
Disclaimer: SWIS is intended strictly for educational purposes, debugging, and offline single-player games. Do not use memory editing tools on online multiplayer titles.
