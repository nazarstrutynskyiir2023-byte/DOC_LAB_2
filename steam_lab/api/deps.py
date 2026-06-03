from __future__ import annotations

from fastapi import Request

from steam_lab.container import SteamLabStack


def get_stack(request: Request) -> SteamLabStack:
    return request.app.state.stack
