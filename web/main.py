"""Entry point for the browser build. See scripts/build_web.py."""

import asyncio

import pygame  # noqa: F401  pygbag scans this file to decide which packages to load.

import nxs_go

asyncio.run(nxs_go.main())
